"""Regression tests for agent, baseline and runner fixes.
Run: python -m unittest discover -s tests -v
"""
import src.determinism  # noqa: F401  (must precede numpy/torch)
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

from benchmark import Workflow, EventDrivenEnv
from src.agent import FAAMORLAgent, DAQTORLBaselineAgent
from src.model import FAAMORLNetwork
from src.run_experiments import check_resumable

ROOT = Path(__file__).resolve().parents[1]
STEM = 's1_big_tasks500_vms5_ccr1p0_rep1'


def greedy_states(w, limit=200):
    """States along a minimum-EFT trajectory."""
    env = EventDrivenEnv(w)
    obs = env.observe()
    for _ in range(limit):
        yield env, obs
        c = min(obs['candidates'], key=lambda x: x['eft_s'])
        obs = env.step(c['task_id'], c['vm_id'])


class AgentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = Workflow(ROOT / 'data' / f'{STEM}.json', ROOT / 'deadlines' / f'{STEM}.csv')
        cls.fa = FAAMORLAgent(cls.w, seed=42)
        cls.daq = DAQTORLBaselineAgent(cls.w, seed=42)

    def same_task_targets(self):
        env = EventDrivenEnv(self.w)
        cands = env.observe()['candidates']
        tid = next(c['task_id'] for c in cands if self.w.children[c['task_id']])
        pairs = [c for c in cands if c['task_id'] == tid]
        self.assertGreater(len(pairs), 1)
        return env, pairs, np.array([self.fa._compute_counterfactual_target(env, c) for c in pairs])

    # --- forecaster targets ---
    def test_critical_path_target_reflects_vm_speed(self):
        _, pairs, t = self.same_task_targets()
        eft = np.array([c['eft_s'] for c in pairs])
        np.testing.assert_allclose(t[:, 0] - t[0, 0], (eft - eft[0]) / self.fa.fe.R_M, atol=1e-5)
        self.assertGreater(np.ptp(t[:, 0]), 0)

    def test_child_release_target_matches_hand_computation(self):
        env, pairs, t = self.same_task_targets()
        # Root task at t=0 with no other parent placed: data is ready at EFT on the same VM.
        for c, row in zip(pairs, t):
            self.assertAlmostEqual(row[1], min(10.0, (c['eft_s'] - env.time) / self.fa.fe.task_scale), places=4)
        self.assertGreater(np.ptp(t[:, 1]), 0)

    def test_contention_target_is_action_conditioned(self):
        _, _, t = self.same_task_targets()
        self.assertTrue((t[:, 2] > 0).all())
        self.assertGreater(np.ptp(t[:, 2]), 0)

    def test_target_does_not_mutate_live_env(self):
        env = EventDrivenEnv(self.w)
        before = env.observe()
        self.fa._compute_counterfactual_target(env, before['candidates'][0])
        self.assertEqual(env.observe(), before)

    def test_audit_forks_are_counted_separately(self):
        a = FAAMORLAgent(self.w, seed=1)
        env = EventDrivenEnv(self.w)
        c = env.observe()['candidates'][0]
        a._compute_counterfactual_target(env, c, count_budget=True)
        a._compute_counterfactual_target(env, c, count_budget=False)
        self.assertEqual((a.total_fork_calls, a.total_fork_steps), (1, 3))
        self.assertEqual((a.audit_fork_calls, a.audit_fork_steps), (1, 3))

    # --- forecaster training ---
    def test_critic_loss_does_not_train_forecaster(self):
        net = FAAMORLNetwork()
        q, _, f, _ = net(torch.randn(12), torch.randn(6, 40))
        q.sum().backward(retain_graph=True)
        self.assertTrue(all(p.grad is None for p in net.forecaster.parameters()))
        f.sum().backward()
        self.assertTrue(any(p.grad.abs().sum() > 0 for p in net.forecaster.parameters()))

    # --- DAQ-TORL baseline ---
    def test_single_free_vm_keeps_only_urgent_pairs(self):
        margin = 0.01 * self.daq.fe.R_M
        checked = 0
        for env, obs in greedy_states(self.w):
            _, p, c = self.daq.fe.extract_state_and_pairs(env, obs)
            kept, x = self.daq._urgency_mask_and_cap(obs, c, p)
            self.assertEqual(x.shape, (len(kept), 36))
            self.assertTrue(1 <= len(kept) <= 48)
            if len(obs['free_vms']) != 1:
                continue
            slack = {k['task_id']: self.w.deadlines[k['task_id']] - k['eft_s'] for k in c}
            urgent = sorted((t for t in slack if slack[t] <= margin), key=slack.get)
            urgent = set(urgent[:math.ceil(0.35 * len(slack))])
            if urgent and len(urgent) < len(slack):
                checked += 1
                self.assertTrue({k['task_id'] for k in kept} <= urgent)
        self.assertGreater(checked, 0)

    def test_paper_features_use_active_energy_and_fixed_weights(self):
        env = EventDrivenEnv(self.w)
        obs = env.observe()
        _, p, c = self.daq.fe.extract_state_and_pairs(env, obs)
        x = self.daq.fe.daq_torl_features(obs, c, p)
        self.assertEqual(x.shape, (len(c), 36))
        np.testing.assert_allclose(x[:, 26], [k['active_energy_j'] / self.daq.fe.R_E for k in c], rtol=1e-5)
        np.testing.assert_array_equal(x[:, 32:], 0.25)

    def test_one_replay_update_per_decision(self):
        a = DAQTORLBaselineAgent(self.w, seed=0)
        a.train(episodes=1)
        self.assertEqual(a.grad_steps, len(self.w.tasks) - 64 + 1)

    # --- reproducibility ---
    def test_entry_points_force_one_thread(self):
        env = dict(os.environ, OMP_NUM_THREADS='4', MKL_NUM_THREADS='4', PYTHONDONTWRITEBYTECODE='1')
        for mod in ('src.infer', 'src.run_experiments', 'src.analyze_and_plot'):
            out = subprocess.run(
                [sys.executable, '-c', f'import {mod}, torch, os; print(torch.get_num_threads(), os.environ["OMP_NUM_THREADS"])'],
                cwd=ROOT, env=env, capture_output=True, text=True, check=True)
            self.assertEqual(out.stdout.split(), ['1', '1'], mod)

    def test_stale_results_are_not_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            check_resumable(d, 'full', 20)
            (d / 'results_full.csv').write_text('x\n')
            check_resumable(d, 'full', 20)  # same code and config: resume allowed
            with self.assertRaises(RuntimeError):
                check_resumable(d, 'full', 10)
            (d / 'run_config_full.json').write_text(json.dumps({'fingerprint': 'old'}))
            with self.assertRaises(RuntimeError):
                check_resumable(d, 'full', 20)
            (d / 'run_config_full.json').unlink()
            with self.assertRaises(RuntimeError):
                check_resumable(d, 'full', 20)


if __name__ == '__main__':
    unittest.main()
