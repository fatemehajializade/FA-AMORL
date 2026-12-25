"""Force single-threaded numerics. Import this BEFORE numpy/torch in every entry point.

Thread count changes floating-point reduction order, which changes the trained
policy and therefore the final schedule.
"""
import os

for _var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[_var] = "1"

import torch  # noqa: E402

torch.set_num_threads(1)
