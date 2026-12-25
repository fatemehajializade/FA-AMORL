# راهنمای دفاع FA-AMORL

همه‌ی اعداد از `rerun_v2/` هستند: `rerun_v2/results/paper_tables.md`، `rerun_v2/submission/results_full.csv` و audit logها. عددهای برد و $p$ در ablation جداگانه از همان CSVها حساب شده‌اند. پوشه‌های `submission/`، `results/` و `figures/` نسخه‌ی قدیمی‌اند و دست نخورده‌اند.

## ۰. پیش از دفاع حتماً بدان

| موضوع | وضعیت |
|---|---|
| ادعای اصلی | میانه‌ی بهبود tardiness روی 30 DAG مصنوعی **21.0%**، Holm $p=0.010$، برد 23/30 |
| چیزی که باید خودت بگویی | میانگین فقط 8.6% با بازه‌ی 95% از -25.0% تا +30.9%؛ در S2 rep3 حدود 5 برابر بدتریم |
| $M$، $E$، $C$ | تفاوت معنادار ندارند |
| اجزای تأییدشده | `AdaptivePreferenceNet` و آموزش RL |
| اجزای بدون سود معنادار | `ActionConditionedForecaster` و cross-pair context |
| baseline ما | در S1 نزدیک مقاله است، ولی در Pegasus هنوز 2 تا 9 برابر tardiness مقاله را دارد |
| ادعای قدیمی 90%+ | **دیگر نگو**؛ baseline قدیمی دو قاعده‌ی مقاله را رعایت نمی‌کرد (سؤال ۱) |
| فایل PDF مقاله | تا وقتی از `.tex` جدید ساخته نشود، اعداد قدیمی را دارد؛ پیش از دفاع دوباره بساز |

## ۱. فایل‌های TA در برابر فایل‌های من

### فایل‌های TA / Benchmark

| فایل | چیست | چطور استفاده کردم |
|---|---|---|
| `benchmark/core.py` | `Workflow`، `EventDrivenEnv`، `replay_schedule` | اجرای محیط و `env.fork()`، بدون تغییر |
| `benchmark/batch_validate.py`، `benchmark/replay.py` | validator رسمی | تأیید 45 خروجی؛ `evaluation_plan` برنامه‌ی اجراها و seedها را می‌دهد |
| `data/*.json` | 33 workflow | ورودی، بدون تغییر |
| `deadlines/*.csv` | 33 بردار deadline ثابت | تنها منبع due date؛ `deadline_ms` داخل JSON استفاده نشده |
| `tests/`، `smoke_test.py` | تست محیط (5 تست) | بررسی سلامت simulator |
| `BENCHMARK_PROTOCOL.md`، `README.md`، `RL_Research_Challenge.pdf` | قوانین و صورت مسئله | مرجع قیدها، فرمول‌ها و ablationهای اجباری |
| `paper/DAQ-TORL_paper.pdf` | مقاله‌ی مرجع | منبع re-implementation و مقایسه با Tables 9 و 10 |
| `DATASET_MANIFEST.csv`، `RELEASE_SHA256.csv` | hash فایل‌ها | اثبات دست‌نخوردگی: هر 76 فایل موجودِ فهرست‌شده match شد |

`RELEASE_SHA256.csv` دو فایل `Research_Challenge_02_EN.pdf` و `.docx` را هم فهرست کرده که با این نام در repo نیستند.

### فایل‌های من

| فایل | نقش |
|---|---|
| `src/` | کل روش، baseline، آزمایش‌ها و تحلیل |
| `rerun_v2/submission/` | 45 schedule، 45 audit log، `results_full.csv`، `validated_metrics.csv` |
| `rerun_v2/results/` | baseline، ablationها، `paper_tables.md/.json` |
| `rerun_v2/figures/` | 4 نمودار |
| `submission/`، `results/`، `figures/` | نتایج قدیمی، فقط برای مقایسه |
| `PRESENTATION.md` | خلاصه‌ی ارائه با جدول و نمودار |
| `demo_presentation.bat` | demo ویندوز؛ 45 schedule داخل `rerun_v2/submission/` را validate می‌کند. هنوز روی ویندوز آزمایش نشده |
| `tests/test_agents.py` | 11 تست برای اصلاحات agentها |
| `paper/FA_AMORL_manuscript.tex/.pdf` | مقاله |
| `REPRODUCIBILITY.md`، `requirements.txt` | دستورهای بازتولید و نسخه‌ی packageها |

`DAQTORLBaselineAgent` در `src/agent.py` هم **کد من** است، نه کد رسمی؛ بسته‌ی TA کد DAQ-TORL ندارد.

## ۲. چه چیزی مهم است، چه چیزی نه

| باز کن و مسلط باش | نادیده بگیر |
|---|---|
| `src/agent.py` (خطوط 107، 198، 232، 372، 500) | `.git/`، `__pycache__/`، `*.pyc`، `venv/` (داخل repo نیست) |
| `src/model.py` (کل فایل، 115 خط) | `results/quick_*` (sanity check) |
| `src/features.py` (خط 149 به بعد) | بقیه‌ی `rerun_v2/submission/audit_logs/*.json`؛ یک نمونه کافی است |
| `PRESENTATION.md` و `rerun_v2/results/paper_tables.md` | تک‌تک CSVهای `rerun_v2/submission/schedules/` |
| `rerun_v2/submission/audit_logs/CyberShake_1000__seed42__audit.json` | `rerun_v2/results/*/schedules/` |
| `paper/FA_AMORL_manuscript.tex` و 4 فایل `rerun_v2/figures/` | جزئیات رسم نمودار در `src/analyze_and_plot.py` |

## ۳. خلاصه‌ی فنی

**معرفی یک‌پاراگرافی:** FA-AMORL یک scheduler رویدادمحور برای DAG در fog-cloud است. در هر تصمیم، **همه‌ی** جفت‌های (ready task, free VM) را امتیاز می‌دهد. یک شبکه پیامدهای آینده‌ی هر جفت را پیش‌بینی می‌کند، شبکه‌ی دیگری وزن چهار هدف $M,E,C,L$ را از روی state تعیین می‌کند و یک Dueling Double-DQN با `argmax Q` تصمیم نهایی را می‌گیرد. برای هر instance جداگانه 20 episode آموزش می‌بیند.

### چهار ماژول

| فایل | کار | الزام پوشش‌داده‌شده |
|---|---|---|
| `src/features.py` | 12 ویژگی global و 40 ویژگی برای هر جفت، از کل `obs['candidates']` | **پوشش کامل Cartesian**؛ بدون mask و cap |
| `src/model.py` | `ActionConditionedForecaster` (4 خروجی)، `AdaptivePreferenceNet` (Softmax)، چهار Q-head | **آینده‌نگری** و **وزن تطبیقی** $w(t)$ |
| `src/agent.py` | آموزش، target با `env.fork()`، ارزیابی با $\epsilon=0$ | **اختیار نهایی RL**: خطوط 397-398 و 444 |
| `src/run_experiments.py` | 45 اجرا، ablation با retrain، replay هر خروجی | **آزمایش کنترل‌شده** با بودجه‌ی 20 episode |

- $Q(s,a)=\sum_k w_k(t)\,Q_k(s,a)$ در `src/model.py:114`
- هر 35 گام یک `fork()`: خود action و سپس 2 گام rollout با min-EFT، فقط برای ساختن target.
- خروجی‌های Forecaster: critical-path impact، child-release delay، backlog روی VMهای سریع، tail SLA risk.
- `loss = q_loss + 0.75·aux + 0.5·future + 0.5·preference` در `src/agent.py:294`؛ critic پیش‌بینی را با `detach` می‌خواند (`src/model.py:105`)

### نتایج: درصد بهبود میانگین گروه (مثبت = بهتر)

هر خانه: **در برابر re-implementation / در برابر Tables 9 و 10 مقاله**

| گروه | $M$ | $E$ | $C$ | $L$ | برد در $L$ |
|---|---|---|---|---|---|
| S1 | -0.65 / +0.89 | -0.43 / +0.67 | -0.02 / -0.07 | +19.95 / +28.69 | 6/10 |
| S2 | -0.06 / +2.03 | +0.00 / +1.43 | +0.00 / -0.26 | +18.40 / -19.06 | 8/10 |
| S3 | -0.93 / -0.20 | -0.73 / -0.21 | -0.08 / -0.09 | +22.76 / -2.13 | 9/10 |
| CyberShake | +0.65 / -2.57 | +0.47 / -1.77 | +0.07 / +0.26 | +68.52 / **-187.60** | 5/5 |
| Inspiral | -1.13 / -0.26 | -0.79 / -0.18 | +0.07 / +0.02 | +73.41 / +9.41 | 5/5 |
| Montage | +1.44 / +6.87 | +1.01 / +5.19 | +0.13 / -0.84 | +66.70 / +33.16 | 4/5 |

در برابر مقاله، $L$ در 3 گروه از 6 گروه بهتر است و در کل 11 خانه از 24 خانه مثبت‌اند.

### آمار زوجی روی 30 DAG مصنوعی (در برابر re-implementation)

| معیار | میانه | میانگین | 95% CI میانگین | Holm $p$ | نتیجه |
|---|---|---|---|---|---|
| $M$ | -0.33% | -0.53% | [-1.04, -0.08] | 0.200 | معنادار نیست |
| $E$ | -0.23% | -0.37% | [-0.75, -0.04] | 0.219 | معنادار نیست |
| $C$ | 0.00% | -0.04% | [-0.10, 0.03] | 0.490 | معنادار نیست |
| $L$ | **+20.95%** | +8.58% | [-25.01, 30.87] | **0.010** | معنادار، 23/30 برد |

### Ablation

| حذف | برد مدل کامل در $L$ (30 DAG) | $p$ بدون تصحیح | میانگین $\Delta L$ (33 instance) | نتیجه |
|---|---|---|---|---|
| Adaptive weights | 25/30 | 0.0003 | +53.68% | سود تأیید شد |
| آموزش (Untrained) | 27/30 | <0.0001 | +1926.54% | سود تأیید شد |
| Future estimator | 14/30 | 0.87 | +1.61% | سود معنادار دیده نشد |
| Cross-pair context | 13/30 | 0.92 | +19.29% | سود معنادار دیده نشد |

در ستون میانگین، مثبت یعنی حذف آن جزء $L$ را بدتر کرد. دو یافته‌ی اول با Holm روی چهار ablation هم معنادار می‌مانند.

## ۴. سناریوی ارائه‌ی ۱۰ دقیقه‌ای

**آماده‌سازی:** در root پروژه باش و محیطی را فعال کن که packageهای `requirements.txt` را دارد؛ Python سیستم روی این لپ‌تاپ `torch` ندارد، ولی `~/venv` دارد.

```bash
# Linux
source ~/venv/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
```

```bat
:: Windows CMD (after activating your environment)
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
```

### ۰:۰۰ تا ۲:۳۰ | اثبات زنده

دو ترمینال باز کن و دستور دوم را همان ابتدا اجرا کن.

```bash
# Terminal 1: tests, then all 45 schedules (output goes to /tmp, not the repo)
python -m unittest discover -s tests -v
python -m benchmark.batch_validate --schedules rerun_v2/submission/schedules --output /tmp/validated_metrics.csv

# Terminal 2: train + deterministic inference (about 1 min)
python -m src.infer --instance data/s1_big_tasks500_vms5_ccr1p0_rep1.json --deadlines deadlines/s1_big_tasks500_vms5_ccr1p0_rep1.csv --output /tmp/demo_schedule.csv
cmp /tmp/demo_schedule.csv rerun_v2/submission/schedules/s1_big_tasks500_vms5_ccr1p0_rep1__seed42.csv && echo SAME
```

- **نشان بده:** `Ran 16 tests ... OK`، `VALIDATED 45 / 45 full schedules`، `sla_tardiness_s` حدود 192385.01 و `SAME`.
- **بگو:** «validator رسمی و دست‌نخورده هر 45 خروجی را replay می‌کند و مدلی که همین حالا از صفر آموزش دید، همان schedule ذخیره‌شده را ساخت.»
- **اگر پرسیدند:** S1 rep1 یکی از 7 باخت ماست (baseline: 132,620). این demo بازتولیدپذیری را نشان می‌دهد، نه برتری را.

### ۲:۳۰ تا ۵:۳۰ | نتایج

`PRESENTATION.md` را در VS Code با `Ctrl+Shift+V` باز کن و به همین ترتیب پیش برو:

| نمودار | جمله‌ی کلیدی |
|---|---|
| `rerun_v2/figures/fig1_group_comparison.png` | «$M,E,C$ حداکثر 1.5% با baseline فرق دارند؛ تفاوت اصلی در $L$ است.» |
| `rerun_v2/figures/fig2_sla_tardiness_log.png` | «محور لگاریتمی است و مقایسه با re-implementation خودمان است، نه عدد مقاله.» |
| `rerun_v2/figures/fig3_ablation_degradation.png` | «وزن تطبیقی و آموزش تأیید شدند. میله‌ی 19% برای cross-pair context معنادار نیست.» |
| `rerun_v2/figures/fig4_adaptive_weights_trajectory.png` | «در CyberShake، $w_L$ از حدود 0.29 به حدود 0.72 می‌رسد؛ در S3 تغییر ملایم‌تر است.» |

S2 rep3 و جدول «در برابر مقاله» را **خودت** مطرح کن، پیش از آن‌که بپرسند.

### ۵:۳۰ تا ۸:۰۰ | اثبات در کد

| محل | بگو |
|---|---|
| `src/features.py:149` | «همه‌ی candidateها، بدون فیلتر.» |
| `src/model.py:23-26` و `45-47` | «پیش‌بینی آینده برای هر جفت؛ وزن‌ها با Softmax، نامنفی و با جمع 1.» |
| `src/model.py:103-114` | «آینده و وزن‌ها وارد Q می‌شوند؛ `detach` نمی‌گذارد critic معنای پیش‌بینی را عوض کند.» |
| `src/agent.py:107-156` | «`env.fork()` فقط target آموزشی می‌سازد.» |
| `src/agent.py:397-398` و `444` | «`argmax Q` مستقیم به `env.step` می‌رود؛ بینشان هیچ override نیست.» |
| `src/agent.py:529-535` و `659-660` | «دو قاعده‌ی مقاله که در baseline اصلاح شدند.» |

### ۸:۰۰ تا ۱۰:۰۰ | مقاله و جمع‌بندی

در مقاله این‌ها را نشان بده: Algorithm 1، جدول گروه‌ها، جدول آماری، مقایسه با مقاله، جدول ablation و بخش Limitations. از PDF تازه‌ساخته استفاده کن.

**جمله‌ی پایانی:** «یک scheduler با پوشش کامل و تصمیم نهایی RL ساختم که در 23 از 30 DAG مصنوعی SLA tardiness را کم می‌کند، با میانه‌ی 21%. این سود برای هر DAG تضمین‌شده نیست و دو جزء از طرح هنوز سود اثبات‌شده ندارند.»

## ۵. سؤال‌های محتمل

### ۱) چرا همه‌چیز را دوباره اجرا کردید و 90% به 21% رسید؟
در بازبینی کد دیدم baseline خودم ضعیف‌تر از توصیف مقاله است:
- **تک VM آزاد:** task فوری باید بر غیرفوری مقدم باشد؛ کد قدیمی این را رعایت نمی‌کرد.
- **Replay update:** مقاله 1 بار در هر تصمیم (Table 7)؛ کد قدیمی هر 2 تصمیم یک بار.
- **ورودی:** 36 ویژگی baseline هم به توصیف مقاله نزدیک‌تر شد.

در FA-AMORL هم targetهای خراب Forecaster اصلاح شد. میانگین $L$ در baseline برای S1 از 2,581,178 به 203,088 رسید. پس بیشتر برتری قبلی از ضعف baseline می‌آمد، نه از قوت روش من. پیش از اجرای دوباره hyperparameterهای FA-AMORL را تنظیم نکردم.

### ۲) در S2 rep3 چه شد؟
FA-AMORL به 440,779 ثانیه رسید و DAQ-TORL به 85,999؛ حدود 5.1 برابر بدتر. علت را **هنوز نمی‌دانم**. روی همین DAG:

| نسخه | $L$ (s) |
|---|---|
| DAQ-TORL | 85,999 |
| بدون Forecaster | 185,394 |
| بدون cross-pair context | 203,129 |
| **مدل کامل** | **440,779** |
| وزن ثابت | 526,090 |

همه‌ی نسخه‌های ما اینجا از baseline بدترند، پس شاید این DAG برای روش ما سخت باشد؛ پراکندگی زیاد نسخه‌ها هم با ناپایداری آموزش سازگار است. با یک seed نمی‌توان این دو را جدا کرد. داده را حذف نکردم. قدم بعدی اجرای چند seed است.

### ۳) اگر بازه‌ی میانگین صفر را دارد، چرا می‌گویید معنادار است؟
این دو، پرسش‌های متفاوتی‌اند. Wilcoxon بر رتبه‌ی اختلاف‌های زوجی تکیه دارد و 23 برد از 30 را می‌بیند ($p=0.010$ پس از Holm). میانگین درصدها به یک مقدار -412.5% بسیار حساس است. پس می‌گویم «در بیشتر DAGها بهتر است»، نه «به‌طور میانگین حتماً بهتر است». به تفکیک گروه و بدون تصحیح، فقط S3 معنادار است ($p=0.006$)؛ S1 ($p=0.49$) و S2 ($p=0.11$) نیستند.

### ۴) اگر Forecaster سودی ندارد، چرا اسم روش Future-Aware است؟
اسم، طراحی را توصیف می‌کند، نه سود اثبات‌شده را. حذف Forecaster نتیجه را به‌طور معنادار بدتر نکرد (14/30، $p=0.87$). روی 450 نمونه‌ی audit، پیش‌بینی critical path، child release و contention از حدس ثابت بهتر است، ولی tail risk بدتر است (MAE برابر 0.025 در برابر 0.016). یعنی بخشی از آینده را یاد می‌گیرد، ولی این اطلاعات تصمیم‌ها را به‌شکل قابل اندازه‌گیری بهتر نکرده است. یک توضیح **آزمایش‌نشده**: ویژگی‌هایی مثل EFT و upward rank شاید همین اطلاعات را از قبل داشته باشند.

### ۵) Cross-pair context چطور؟ نمودار 19% بدتر شدن نشان می‌دهد.
آن عدد میانگین درصدها روی 33 instance است و چند مورد بزرگ آن را بالا می‌برند. در آزمون زوجی مدل کامل فقط 13/30 برد دارد ($p=0.92$). این ablation هم کامل نیست: Forecaster هنوز میانگین candidateها را می‌بیند. «سود معنادار دیده نشد» هم به معنی «ثابت شد اثری ندارد» نیست.

### ۶) سود وزن‌های تطبیقی چقدر محکم است؟
محکم‌ترین یافته درباره‌ی اجزاست: 25/30، $p=0.0003$، و با Holm هم معنادار می‌ماند. سه قید دارد:
- هدف آموزشی وزن‌ها یک فرمول دستی stress است (`src/agent.py:271-281`). پس شواهد از «وزن‌دهی وابسته به state» حمایت می‌کند، نه از «کشف خودکار ترجیحات».
- در اجرای قدیمی همین مقایسه معنادار نبود (16/30، $p=0.54$).
- در CyberShake با seed 42، وزن ثابت بهتر بود (4,532 در برابر 17,637).

### ۷) baseline شما هنوز چقدر با مقاله فاصله دارد؟
در $M,E,C$ بین -5.5% و +3.2%. در $L$:

| گروه | مقاله | baseline ما | نسبت |
|---|---|---|---|
| S1 | 228,000 | 203,088 | 0.89 |
| S2 | 131,000 | 191,141 | 1.46 |
| S3 | 178,000 | 235,366 | 1.32 |
| CyberShake | 4,519 | 41,289 | 9.14 |
| Inspiral | 4,373 | 14,898 | 3.41 |
| Montage | 214 | 430 | 2.01 |

علت باقی‌مانده را پیدا نکرده‌ام. کد مرجع و نتایج per-instance مقاله را ندارم و `README.md` هم می‌گوید بازتولید عددی کامل مقاله تأیید نشده است. پس بهبود 67 تا 73 درصدی Pegasus فقط در برابر baseline خودم معتبر است. در برابر مقاله، S1، Inspiral و Montage بهترند و S2، S3 و CyberShake بدتر.

### ۸) چرا هدف بیش از 5% در هر 24 خانه محقق نشد؟
در برابر re-implementation فقط 6 خانه (هر شش $L$) و در برابر مقاله 5 خانه از 5% گذشتند. دو روش در $M,E,C$ بسیار به هم نزدیک‌اند. صورت مسئله این هدف را aspirational می‌داند و آستانه را تغییر ندادم.

### ۹) از کجا معلوم heuristic جای RL تصمیم نمی‌گیرد؟
- **کد:** `argmax(q_np)`، بعد `candidates[act_idx]`، بعد `env.step`؛ هیچ mask یا اصلاحی در کار نیست.
- **Audit:** در هر 1800 تصمیم ثبت‌شده `feasible_pairs == evaluated_pairs`. در 669 مورد بیش از 48 جفت (cap مقاله‌ی DAQ-TORL) داشتیم و بیشینه 1603 بود. هر log فقط 40 تصمیم نمونه دارد.
- **Untrained:** مدل آموزش‌دیده در 27/30 بهتر است.

**صادقانه بگو:** heuristic در *آموزش* نقش دارد: reward shaping، auxiliary loss با ضریب 0.75، target وزن‌ها و rollout با min-EFT. پس بگو «اختیار نهایی با RL است»، نه «هیچ heuristic نداریم».

### ۱۰) بودجه‌ی محاسباتی دو روش برابر است؟
تعداد episode برابر است (20)، بقیه نه:

| مورد | DAQ-TORL | FA-AMORL |
|---|---|---|
| gradient step در هر instance | 9,937 تا 19,937 | 1,239 تا 2,499 |
| batch | 64 | 12 |
| زمان آموزش نسبی | 1 | 1.16 تا 1.50 |
| training fork calls | 0 | 300 تا 580 |

forkهای audit جدا شمرده می‌شوند (`audit_fork_calls`)، در `infer_time_s` نیستند و روی انتخاب action اثری ندارند.

### ۱۱) نتایج روی seedهای مختلف Pegasus پایدار است؟
پنج seed: 42، 1042، 2042، 3042، 4042. مقادیر mean ± SD (CV):

| Topology | $M$ (s) | $L$ (s) | CV مقاله برای $L$ |
|---|---|---|---|
| CyberShake | 590.02 ± 7.32 (1.24%) | 12996 ± 3655 (28.12%) | 36.20% |
| Inspiral | 5468.81 ± 30.42 (0.56%) | 3962 ± 1054 (26.60%) | 24.74% |
| Montage | 302.31 ± 3.48 (1.15%) | 143.0 ± 85.9 (60.08%) | 71.96% |

$M,E,C$ پایدارند؛ $L$ نوسان زیادی دارد. پنج seed روی یک topology پنج workflow مستقل نیستند، پس نتیجه **توصیفی** است.

## ۶. بگو / نگو

| نگو | بگو |
|---|---|
| «از DAQ-TORL 90% بهترم» | «میانه‌ی بهبود $L$ در برابر re-implementation خودم 21% است، با 23 برد از 30» |
| «میانگین 21% بهبود» | «میانه 21%؛ میانگین 8.6% با بازه‌ای که صفر را دارد» |
| «در همه‌ی معیارها معنادار است» | «فقط $L$ معنادار است» |
| «Forecaster باعث بهبود شد» | «سود معناداری از Forecaster و cross-pair context ندیدم» |
| «S2 rep3 نویز است» | «یک شکست واقعی است و علتش را هنوز نمی‌دانم» |
| «baseline من همان DAQ-TORL مقاله است» | «re-implementation من است و در Pegasus هنوز فاصله‌ی زیادی دارد» |
| «مدل به DAG جدید تعمیم می‌یابد» | «بهینه‌سازی per-instance است؛ zero-shot آزمایش نشده» |
