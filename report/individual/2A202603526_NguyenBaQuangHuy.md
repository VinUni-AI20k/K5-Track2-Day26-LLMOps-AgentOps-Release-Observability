# Báo cáo cá nhân · Day26 Release gate — NguyenBaQuangHuy-2A202603526

> Mọi nhận định dưới đây đều dẫn trực tiếp từ số liệu chạy thực tế với MSSV `2A202603526`, các file report JSON trong `submission/reports/`, `release/registry.json`, `release/audit_log.jsonl`, và trace trên Langfuse Cloud (`https://us.cloud.langfuse.com`).

## 1. Thông tin

- Họ tên: Nguyễn Bá Quang Huy
- MSSV (trùng `student.yaml`): `2A202603526`
- Email: `quanghuynguyenba@gmail.com`
- Link repository: `https://github.com/quanghuynguyenba/K5-Track2-DAY26-NguyenBaQuangHuy-2A202603526-LLMOps-AgentOps-Release-Observability`
- Dataset version (in ra khi chạy `eval`): `ds-c0c33246a8` (main, 20 tickets) · `ds-a1dd943d86` (peak, 20 tickets)
- Hệ điều hành / Python: Windows / Python 3.12.10 (`.venv`)

## 2. CP1 — Trace agent ADK

- Trace Example 1 (span tool), Example 2 (tên/tag/metadata), Example 3 (span từng agent), Example 4 (score):
  - **Example 1** (`say_hello` tool call): trace id `ba26c238ac170d44276393ff704201a2` — gồm các span `invocation [hello_app]` (CHAIN), `agent_run [hello_agent]` (AGENT), `call_llm` (GENERATION), `say_hello` (TOOL). Ảnh: `submission/evidence/cp1-trace-example1.png` *(cần bổ sung ảnh chụp từ Langfuse UI hoặc bật Share public link)*
  - **Example 2** (named trace + tags + metadata): trace id `673557972cdefb13e0f2cd3e861ac766` — trên Langfuse ghi nhận `attributes.langfuse.trace.name = "hello-agent-request"`, `attributes.langfuse.trace.tags = ["google-adk", "cookbook"]`, metadata `example = "named-trace"`, `user.id = "2A202603526"`, `session.id = "demo-session-2"`. Ảnh: `submission/evidence/cp1-trace-named.png` *(cần bổ sung ảnh chụp từ Langfuse UI hoặc bật Share public link)*
  - **Example 3** (multi-agent workflow `research_pipeline`): trace id `5278c906093a66a7f8a3397951a04415` — gồm `invoke_workflow research_pipeline` (CHAIN), `agent_run [researcher]` (AGENT) + `call_llm` (GENERATION), sau đó `agent_run [writer]` (AGENT) + `call_llm` (GENERATION) tóm tắt đúng nội dung `researcher` qua session state `{research_findings}`. Ảnh: `submission/evidence/cp1-trace-pipeline.png` *(cần bổ sung ảnh chụp từ Langfuse UI hoặc bật Share public link)*
  - **Example 4** (scored trace `adk-request`): trace id `9e423b945f8a07c48aeaeb35e2066399` — gắn score `user-feedback = 1` (`NUMERIC`, id `bfd212361bdd5e8c`, comment `"The answer was helpful."`). Ảnh: `submission/evidence/cp1-trace-score.png` *(cần bổ sung ảnh chụp từ Langfuse UI hoặc bật Share public link)*
- **Vì sao Example 2 phải dùng `run_async()`:**
  `propagate_attributes(...)` lưu các thuộc tính OTel (`trace_name`, `tags`, `metadata`) vào OpenTelemetry `contextvars` hiện tại của event loop/async task. Hàm đồng bộ `runner.run(...)` của Google ADK tự tạo một thread/event loop riêng ở bên trong để chạy agent nên không kế thừa `contextvars` từ coroutine đang bao ngoài, khiến các span con (`673557972cdefb13e0f2cd3e861ac766` cần có `attributes.langfuse.trace.name`, `attributes.langfuse.trace.tags`, `example: named-trace`) không nhận được thuộc tính từ `propagate_attributes`. Khi dùng `async for event in runner.run_async(...)` trong cùng async context, OTel context được truyền xuyên suốt xuống mọi span `invocation [hello_app]`, `agent_run [hello_agent]`, `call_llm` và `say_hello`.

## 3. CP2 — Release unit và baseline

- **Digest của v1:** `sha256:417e8368e80dc27a` (đã đăng ký trong `release/registry.json`, `langfuse_version: 1`).
- **Trường nào nằm trong digest, trường nào không, vì sao:**
  - Nằm trong digest (`PINNED_FIELDS`): `model`, `params`, `prompt`, `tools` — vì đây là các thành phần trực tiếp quyết định hành vi suy luận, định dạng output, chi phí và độ trễ của LLM/agent.
  - Không nằm trong digest: `name`, `description`, `commit_message` và các trường mô tả khác — vì chúng chỉ phục vụ con người đọc/ghi chú, không làm thay đổi hành vi runtime của model. Nhờ tách bạch như vậy, chỉnh sửa mô tả không tạo ra phiên bản hành vi giả mới, còn đổi bất kỳ trường pinned nào (kể cả key lồng trong `params` như `temperature: 0.2 -> 0.3`) đều sinh digest khác.
- **Metric baseline v1** (`submission/reports/eval-v1-417e8368.json`, version label `v1-417e8368`, dataset `ds-c0c33246a8`):
  - `score`: `75.0%` (`0.75`)
  - `category_acc`: `90.0%` · `priority_acc`: `65.0%` · `escalate_acc`: `70.0%`
  - `json_valid_rate`: `100.0%` · `tool_error_rate`: `0.0%`
  - `p95_latency_ms`: `1073.5 ms` (`1074 ms`)
  - `cost_per_item_usd`: `$0.000065`
- **Field yếu nhất và 2 trace minh họa:**
  - Field yếu nhất là **`priority`** (chỉ đạt **`65.0%`**, sai 7/20 ticket). Ảnh lọc Langfuse theo version `v1-417e8368`: `submission/evidence/cp2-langfuse-filter-v1.png` *(cần bổ sung ảnh chụp)*.
  - **Minh họa 1 — Ticket `T003` / trace `8edd23b93c010c303fc08dbdff36ee3c`:** Khách hàng doanh nghiệp hạng VIP phản ánh đơn `LX571497` giao trễ 5 ngày (gold: `category="giao_tre", priority="P1", escalate=true`). Output của v1 trả về `{"category": "giao_tre", "priority": "P3", "escalate": true, ...}` -> sai `priority` (`P3` thay vì `P1`) vì prompt v1 không định nghĩa tiêu chí phân biệt `P1`/`P2`/`P3`.
  - **Minh họa 2 — Ticket `T016` / trace `aecfa761a8f3fd5dc436e1b786afc32d`:** Đơn `LX304038` ghi sai số nhà, đang giữ ở bưu cục Huế (gold: `category="sai_dia_chi", priority="P2", escalate=false`). Output của v1 trả về `{"category": "sai_dia_chi", "priority": "P3", "escalate": true, ...}` -> sai cả `priority` (`P3` thay vì `P2`) và `escalate` (`true` thay vì `false`).
- **Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký, và vì sao như vậy là đúng:**
  Khi thử đổi `temperature: 0.2 -> 0.3` trong `release/bundles/v1.yaml` rồi chạy `python src/run.py eval --label production`, CLI dừng ngay với lỗi exit code 1:
  `File release/bundles/v1.yaml đã bị sửa sau khi đăng ký: digest sha256:2eaefc509b849db2 khác sha256:417e8368e80dc27a trong registry. Version là bất biến — hoàn tác thay đổi và tạo bundle mới.`
  Cơ chế này đúng vì `v1` là release unit bất biến đã gắn với kết quả eval baseline và nhãn `production`: nếu cho phép sửa tại chỗ, nhãn `production` sẽ trỏ tới một cấu hình chưa hề qua eval gate và phá vỡ khả năng đối chiếu/rollback. (Đã hoàn tác `v1.yaml` về đúng digest `sha256:417e8368e80dc27a`).

## 4. CP3 — Eval gate

- **Lần `INCONCLUSIVE`:**
  - Lệnh: `python src/run.py eval --bundle release/bundles/v1.yaml --limit 10 --out scratch/eval-v1-limit10.json` rồi `python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate scratch/eval-v1-limit10.json`
  - Kết quả: `GATE (gate-v1): INCONCLUSIVE` (exit code `2`), lý do: `candidate có n=10 < min_samples=15`. Log: [cp3-gate-inconclusive.txt](file:///e:/AI_Vin/K5-Track2-DAY26-NguyenBaQuangHuy-2A202603526-LLMOps-AgentOps-Release-Observability/submission/evidence/cp3-gate-inconclusive.txt).
- **Lần thử với bundle `scratch/`:**
  - Tạo [v1-temp.yaml](file:///e:/AI_Vin/K5-Track2-DAY26-NguyenBaQuangHuy-2A202603526-LLMOps-AgentOps-Release-Observability/scratch/v1-temp.yaml) (digest `sha256:a33ffb63ffb9a93f`, tăng `temperature` từ `0.2` lên `0.8`).
  - Lệnh: `python src/run.py eval --bundle scratch/v1-temp.yaml --out scratch/eval-v1-temp.json` (score giảm còn `71.7%`: `cat 80.0%, pri 65.0%, esc 70.0%`), sau đó `python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate scratch/eval-v1-temp.json`.
  - Kết quả: `GATE (gate-v1): FAIL` (exit code `1`). Check đạt: `json_valid_rate = 1.0000 >= 0.95`, `tool_error_rate = 0.0000 <= 0.05`, `p95_latency_ratio = 1.0000 <= 1.3`, `cost_ratio = 1.0000 <= 2.0`. Check hỏng: `score_drop = 0.0333 <= 0.02` (`0.7500 - 0.7167 = 0.0333`, vượt ngưỡng tụt tối đa 2 điểm %). Log: [cp3-gate-scratch.txt](file:///e:/AI_Vin/K5-Track2-DAY26-NguyenBaQuangHuy-2A202603526-LLMOps-AgentOps-Release-Observability/submission/evidence/cp3-gate-scratch.txt).
- **`INCONCLUSIVE` khác `FAIL` thế nào, vì sao không được coi là `PASS`:**
  `FAIL` nghĩa là đã có đủ bằng chứng (`n >= 15`, `judge_coverage >= 0.9`, baseline metric > 0) và candidate thực sự vi phạm ít nhất một check chất lượng/chi phí/độ trễ. `INCONCLUSIVE` nghĩa là chưa đủ bằng chứng để kết luận (thiếu mẫu, judge chưa chấm đủ, hoặc thiếu metric). Nếu coi `INCONCLUSIVE` là `PASS` ("không thấy lỗi tức là tốt"), một bản lỗi chạy trên tập mẫu quá nhỏ hoặc khi judge bị timeout sẽ lọt thẳng lên production mà không có kiểm chứng.
- **Vì sao `score_drop` so với baseline:**
  Nếu chỉ đặt một ngưỡng tuyệt đối (ví dụ `score >= 0.70`), một hệ thống đang đạt `0.85` tụt xuống `0.72` (hoặc `0.75` tụt xuống `0.717` như `scratch/v1-temp.yaml` ở trên) vẫn nằm trên ngưỡng tuyệt đối nhưng chất lượng đã thoái lui thực sự. So `baseline.score - candidate.score <= score_drop_max (0.02)` giúp phát hiện ngay regression tương đối so với bản đang phục vụ người dùng.

## 5. CP4 — Candidate và phát hành

- **Thay đổi trong `v2.yaml` và điểm yếu nhắm tới:**
  Trong [v2.yaml](file:///e:/AI_Vin/K5-Track2-DAY26-NguyenBaQuangHuy-2A202603526-LLMOps-AgentOps-Release-Observability/release/bundles/v2.yaml) (`sha256:ac63287005d0d560`), giữ nguyên `model: logix-mini`, `temperature: 0.2`, `max_tokens: 256` và `tools`, chỉ bổ sung vào `prompt` quy tắc phân loại rõ ràng cho `P1`/`P2`/`P3` (nhắm vào `priority` yếu nhất ở CP2: `65.0%`), quy tắc `escalate` (`true` khi `P1`/khách VIP/giá trị thiệt hại lớn), và 1 ví dụ minh họa.
- **Metric v1 → v2** (từ `rel-ab027111e1-baseline.json` và `rel-ab027111e1-candidate.json`):

| Metric | v1 (`sha256:417e8368e80dc27a`) | v2 (`sha256:ac63287005d0d560`) |
|---|---:|---:|
| `score` | 75.0% (0.7500) | 93.3% (0.9333) |
| `category` / `priority` / `escalate` | 90.0% / 65.0% / 70.0% | 95.0% / 95.0% / 90.0% |
| `p95 latency` | 1073.5 ms | 1132.3 ms |
| `cost / item` | $0.000065 | $0.000087 |

- **Đánh đổi cost/latency so với giới hạn trong policy:**
  Do prompt dài hơn (thêm luật `P1`/`P2`/`P3`, luật `escalate` và ví dụ), token đầu vào tăng nên:
  - `p95_latency_ratio = 1.0548` (tăng ~5.5%, từ `1073.5 ms` lên `1132.3 ms`), thấp hơn nhiều so với giới hạn `p95_latency_ratio_max = 1.3`.
  - `cost_ratio = 1.3385` (tăng ~33.8%, từ `$0.000065` lên `$0.000087`/ticket), thấp hơn nhiều so với giới hạn `cost_ratio_max = 2.0`.
  Đổi lại, `score` tăng `+18.3` điểm % (`priority` tăng `+30.0` điểm %, `escalate` tăng `+20.0` điểm %), `json_valid_rate` giữ `100.0%` và `tool_error_rate` giữ `0.0%`.
- **Release `paused` và `promoted`:**
  - Lần `--judge-timeout 0.3` → **`PAUSED`**: release id `rel-fc751dc881` (`judge_coverage = 0.7500 < 0.9`, production giữ nguyên `v1`). Evidence: `submission/reports/rel-fc751dc881-baseline.json`, `submission/reports/rel-fc751dc881-candidate.json`, `submission/reports/rel-fc751dc881-gate.json`.
  - Lần chạy đầy đủ → **`PROMOTED`**: release id `rel-ab027111e1` (gate `PASS`, production chuyển sang `v2`). Evidence: `submission/reports/rel-ab027111e1-baseline.json`, `submission/reports/rel-ab027111e1-candidate.json`, `submission/reports/rel-ab027111e1-gate.json`.
- **Link PR có check `eval-gate` xanh:** *(cần bổ sung link PR từ branch `feat/v2-bundle` → `main` và ảnh `submission/evidence/cp4-pr-green.png`)*
- **So sánh trace v1 và v2 trên cùng một ticket (`T003` — khách VIP đơn trễ 5 ngày):**
  - `v1` (trace `bc79184ac36af76ef4f87190ee3a1150` trong `rel-ab027111e1-baseline.json`, và `8edd23b93c010c303fc08dbdff36ee3c` ở CP2): trả `priority: "P3"` (sai), `latency = 1041.0 ms`, `cost = $0.00006585`.
  - `v2` (trace `e03b9331930801c81284fab80564a7d1` trong `rel-ab027111e1-candidate.json`): trả `priority: "P1"` (đúng), `latency = 1099.8 ms`, `cost = $0.0000879`. Ảnh so sánh trên Langfuse: `submission/evidence/cp4-trace-v1-vs-v2.png` *(cần bổ sung ảnh chụp)*.

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline (UTC, từ `release/audit_log.jsonl` & `submission/reports/`):**
  1. `2026-12-12T06:16:42Z` — `make-fault` tạo [v3-hotfix.yaml](file:///e:/AI_Vin/K5-Track2-DAY26-NguyenBaQuangHuy-2A202603526-LLMOps-AgentOps-Release-Observability/release/bundles/v3-hotfix.yaml) (`sha256:b48d17dd7f226f86`) với commit message `"Nâng model để tăng chất lượng phân loại"`.
  2. `2026-12-12T06:16:43Z` — Chạy `release --candidate release/bundles/v3-hotfix.yaml` (`rel-68527bdcfd`) → gate trả `FAIL`, action **`blocked`**, production giữ nguyên `v2`.
  3. `2026-12-12T06:17:11Z` — Sales ép đẩy gấp, chạy `release` với `--override emergency-promotion-v1 --ticket INC-20261212` (`rel-d7feb23ba7`) → action **`override-promoted`**, production lên `v3`.
  4. `2026-12-12T06:17:15Z` — Chạy `eval --label production` (`eval-main-e772a500`, file `submission/reports/eval-v3-hotfix-b48d17dd.json`) quan sát production trên Langfuse (`v3-b48d17dd`), xác nhận latency và chi phí tăng vọt đúng như gate cảnh báo.
  5. `2026-12-12T06:17:16Z–06:17:17Z` — Chạy `rollback --to-version 2 --ticket INC-20261212` (`rel-de8e51708b`) → action **`rolled-back`**, production quay về `v2` (`sha256:ac63287005d0d560`).
- **Thay đổi trong hotfix (`diff` với `v2`):**
  Trường pinned thay đổi duy nhất là `model`: `"logix-mini"` → `"logix-pro"` (digest đổi từ `sha256:ac63287005d0d560` sang `sha256:b48d17dd7f226f86`).
- **Nguyên nhân gốc và chuỗi bằng chứng:**
  - **Trường bị đổi:** `model` đổi sang `logix-pro` (`base_ms` 350 → 950 ms, `in_price` $0.15 → $2.50/1M token, `out_price` $0.60 → $10.00/1M token).
  - **Biểu hiện trong trace trên Langfuse** (lọc version `v3-b48d17dd` từ `eval-v3-hotfix-b48d17dd.json`):
    - Trace `0b3842e153e41aca285b3e939ab76f1d` (ticket `T003`): model `logix-pro`, `latency_ms = 1951.2 ms` (so với `1099.8 ms` ở v2), `cost_usd = $0.001465` (so với `$0.0000879` ở v2, gấp ~16.7x).
    - Trace `6f9992222d6c7af2eceb48996aec176a` (ticket `T016`): model `logix-pro`, `latency_ms = 1986.3 ms` (đúng mức p95 của cả đợt chạy, so với `1132.3 ms` ở v2), `cost_usd = $0.0014425` (so với `$0.00008655` ở v2, gấp ~16.7x).
    - Ảnh trace: `submission/evidence/cp5-trace-hotfix-1.png`, `submission/evidence/cp5-trace-hotfix-2.png` *(cần bổ sung ảnh chụp)*.
  - **Check gate hỏng** (`submission/reports/rel-68527bdcfd-gate.json`):
    - `p95_latency_ratio = 1.7542` (p95 tăng từ `1132.3 ms` lên `1986.3 ms`) — **FAIL** ngưỡng `<= 1.3`.
    - `cost_ratio = 16.6092` (chi phí/ticket tăng từ `$0.000087` lên `$0.001445`) — **FAIL** ngưỡng `<= 2.0`.
- **Nếu policy chỉ có ngưỡng tuyệt đối, lỗi này có bị bắt không?**
  **Không.** Với `v3-hotfix.yaml`, các ngưỡng tuyệt đối trong `policy.yaml` đều đạt hoàn hảo (`json_valid_rate = 1.0 >= 0.95`, `tool_error_rate = 0.0 <= 0.05`), thậm chí `score` còn tăng lên `98.3%`. Chỉ nhờ các ngưỡng tương đối so với baseline (`p95_latency_ratio <= 1.3` và `cost_ratio <= 2.0`) gate mới phát hiện được việc độ trễ tăng 1.75x và chi phí tăng 16.61x.
- **Override:**
  - `reason`: `"Sales yeu cau day hotfix khan cap trong dem du vuot nguong chi phi va latency"` · `ticket`: `"INC-20261212"`.
  - **Cách kiểm soát override:** Chỉ cho phép các tên override nằm trong `allowed_overrides`, bắt buộc kèm `reason` + `ticket` sự cố có thật, giới hạn quyền người được phép override (cần xác nhận từ tech lead/on-call thay vì cá nhân tự bật), đặt thời hạn tự động hết hiệu lực (TTL) hoặc yêu cầu mở post-incident review ngay sau đó.
- **Rollback:**
  - Lệnh: `python src/run.py rollback --to-version 2 --reason "Chi phi tang 16.6x va p95 latency tang 1.75x vuot nguong policy" --ticket INC-20261212`
  - Thời gian thực hiện: ~1 giây (`2026-12-12T06:17:16Z` cập nhật label trong registry → `06:17:17Z` ghi audit `rel-de8e51708b`).
  - **Vì sao nhanh hơn rollback code:** Vì `v2` đã được đóng gói thành release unit bất biến và đã qua kiểm định trước đó; rollback chỉ là **dời con trỏ/nhãn `production` từ v3 về v2** trong registry (và trên Langfuse Prompt Management), không cần sửa code, build lại container hay chạy lại toàn bộ bộ test/eval CI.
- **Phòng ngừa:**
  Bổ sung thêm ngưỡng cảnh báo/trần chi phí và độ trễ tuyệt đối kết hợp với budget alert trên Langfuse; tách riêng quy trình nâng cấp model (luôn yêu cầu canary tỉ lệ nhỏ theo session trước khi tăng 100% traffic) và yêu cầu phê duyệt 2 người (two-person approval) cho mọi `emergency-promotion-v1`.
- **Link PR có check `eval-gate` đỏ:** *(cần bổ sung link PR từ branch `hotfix/v3` → `main` và ảnh `submission/evidence/cp5-pr-red.png`, không merge PR)*

## 7. Bonus

- **B1 — Canary (`src/lab/canary.py` & `tests/test_my_canary.py`):**
  - Đã cài `StickyRouter.assign` và `StickyRouter.abort`.
  - 3 test tự viết trong [test_my_canary.py](file:///e:/AI_Vin/K5-Track2-DAY26-NguyenBaQuangHuy-2A202603526-LLMOps-AgentOps-Release-Observability/tests/test_my_canary.py) kiểm tra: (1) session đang mở không bị đổi cohort khi tăng tỉ lệ `5% -> 25%` hoặc giảm `5% -> 0%`; (2) `abort()` đưa `canary_percent = 0`, trả danh sách session canary đã sắp xếp để drain có kiểm soát, session cũ vẫn giữ `"canary"` trong khi session mới đi `"stable"`; (3) `end_session()` giải phóng assignment để ticket mới có thể được phân bổ lại. Các test này fail ngay nếu `assign` bốc thăm lại ở mỗi lượt.
  - **Vì sao hash ổn định theo `session_id` vẫn chưa đủ nếu mỗi lượt đánh giá lại theo tỉ lệ hiện tại:** Một session có `bucket(session_id) = 12` sẽ nằm ngoài canary khi `canary_percent = 5` (`12 < 5` là sai → `stable`), nhưng nếu mỗi lượt đều so lại `bucket < canary_percent` thì khi tăng lên `25%` (`12 < 25` là đúng), chính ticket đang mở đó sẽ bị đổi sang bundle canary giữa chừng, gây mâu thuẫn ngữ cảnh/hành vi trong cùng một hội thoại.
- **B2 — Drift (`src/lab/drift.py`, `submission/evidence/b2-drift.txt`, `submission/reports/eval-v2-peak.json`):**
  - Kết quả `python src/run.py drift`: **`PSI = 1.0847 -> drift`** (phân phối category lệch mạnh giữa dữ liệu thường và mùa cao điểm: `giao_tre` `50.0% -> 57.5%`, `hang_hong` `25.0% -> 5.0%`, `sai_dia_chi` `10.0% -> 17.5%`, `hoan_tien` `15.0% -> 10.0%`, `khac` `0.0% -> 10.0%`).
  - Kết quả `python src/run.py eval --label production --dataset peak`: dù vẫn là bundle `v2` (`sha256:ac63287005d0d560`), **`score` giảm từ `93.3%` xuống `83.3%`** (`cat 95.0% -> 75.0%`, `pri 95.0% -> 85.0%`, `esc 90.0%`), và **`json_valid_rate` giảm từ `100.0%` xuống `90.0%`** (trace ví dụ `P001`: `700a0346ad1ef94899ed6ee84ccaef11`). Điều này chứng minh drift dữ liệu đầu vào làm tụt metric production dù bundle không hề thay đổi.
  - **Đề xuất ngưỡng cảnh báo:** Tính PSI theo cửa sổ trượt (rolling window, tối thiểu `N >= 100` ticket để tránh nhiễu mẫu nhỏ); đặt mức `watch` khi `0.1 <= PSI <= 0.2` (cảnh báo nhẹ/theo dõi) và chỉ phát `alert` khi `PSI > 0.2` duy trì trong 2–3 cửa sổ liên tiếp, tránh báo động giả khi lưu lượng thay đổi nhất thời.

## 8. Khó khăn và cách xử lý

- **Lỗi 401 `Invalid credentials. Confirm that you've configured the correct host` ở CP1:** Khi cấu hình `.env`, `LANGFUSE_BASE_URL` mặc định là `https://cloud.langfuse.com` (EU) trong khi project Langfuse Cloud được tạo ở region US (`https://us.cloud.langfuse.com`), và ban đầu điền nhầm Project ID vào `LANGFUSE_PUBLIC_KEY`. Sau khi kiểm tra API `/api/public/projects` trên các region, cập nhật đúng `pk-lf-...`, `sk-lf-...` cùng `LANGFUSE_BASE_URL=https://us.cloud.langfuse.com`, `auth_check()` đạt `True` và toàn bộ trace được ghi nhận.
- **Lệnh git và network trong sandbox:** Cần bật chạy ngoài sandbox khi cài dependencies và gửi trace tới Langfuse/Gemini API, đồng thời kiểm tra kỹ `.gitignore` và khôi phục `.env.example` về đúng trạng thái gốc để không làm lộ API key.

## 9. Tự đánh giá

- **Điểm tự chấm theo `RUBRIC.md`:**
  - C1 (Trace agent ADK): 10/10 (sau khi bổ sung 4 ảnh trace CP1)
  - C2 (Release unit và baseline): 15/15 (sau khi bổ sung ảnh filter v1)
  - C3 (Eval gate): 25/25
  - C4 (Candidate và phát hành): 20/20 (sau khi mở/merge PR xanh `v2.yaml` và bổ sung ảnh PR + ảnh so trace)
  - C5 (Sự cố hotfix): 20/20 (sau khi mở PR đỏ `v3-hotfix.yaml` và bổ sung ảnh PR + ảnh trace)
  - C6 (Báo cáo và nộp bài): 10/10
  - Bonus B1 + B2: 10/10
- **Điều học được nhiều nhất:**
  Tách biệt khái niệm **release unit bất biến** (bundle có digest) với **nhãn di động** (`production`), nhờ đó mọi trace trên Langfuse đều truy vết ngược được về đúng phiên bản cấu hình và việc rollback chỉ là thao tác dời nhãn trong 1 giây. Đồng thời thấy rõ vì sao eval gate cần cả kiểm tra đủ bằng chứng (`INCONCLUSIVE ≠ PASS`) lẫn chỉ số tương đối so với baseline (`score_drop`, `p95_latency_ratio`, `cost_ratio`) thay vì chỉ kiểm tra ngưỡng tuyệt đối.

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: `README.md`, `CHECKPOINTS.md`, `RULES.md`, `RUBRIC.md`, `SUBMISSION.md`, tài liệu Google ADK & Langfuse OTel Integration.
- Công cụ AI đã dùng: Trợ lý lập trình AI (Antigravity) hỗ trợ hoàn thiện code TODO (`part1_adk_tracing.py`, `bundle.py`, `gate.py`, `release.py`, `canary.py`, `drift.py`), viết test bổ sung, chạy kiểm tra các checkpoint và tổng hợp số liệu báo cáo từ các report/trace thực tế.
