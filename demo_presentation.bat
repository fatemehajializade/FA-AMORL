@echo off
rem FA-AMORL demo. Single-threaded and deterministic; writes only to %TEMP%.
setlocal
cd /d "%~dp0"
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set PYTHONHASHSEED=0
set INST=s1_big_tasks500_vms5_ccr1p0_rep1
set OUT=%TEMP%\fa_amorl_demo
if not exist "%OUT%" mkdir "%OUT%"

python -m unittest discover -s tests -v || goto :fail
python -m benchmark.batch_validate --schedules rerun_v2/submission/schedules --output "%OUT%\validated_metrics.csv" || goto :fail
python -m src.infer --instance data/%INST%.json --deadlines deadlines/%INST%.csv --output "%OUT%\demo_schedule.csv" --episodes 20 --seed 42 || goto :fail
echo Demo finished. Outputs: %OUT%
exit /b 0

:fail
echo Demo FAILED.
exit /b 1
