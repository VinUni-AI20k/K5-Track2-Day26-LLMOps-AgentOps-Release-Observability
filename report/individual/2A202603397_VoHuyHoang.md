# Báo cáo cá nhân · Day26 Release gate — VoHuyHoang-2A202603397

> Nhận định trong báo cáo cần dựa trên trace, report và audit của chính mình. Không đưa API key hoặc dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Vo Huy Hoang
- MSSV: 2A202603397
- Email: 26ai.hoangvh4@vinuni.edu.vn
- Link repository: https://github.com/ferr2764/K5-Track2-DAY26-VoHuyHoang-2A202603397-LLMOps-AgentOps-Release-Observability
- Dataset version: Chưa chạy eval CP2.
- Hệ điều hành / Python: Windows 11 / Python 3.12.10

## 2. CP1 — Trace agent ADK

Các trace đã được gửi lên Langfuse và ảnh chụp nằm trong [`submission/evidence/CP1/`](../../submission/evidence/CP1/).

| Ví dụ | Trace ID | Bằng chứng |
|---|---|---|
| Example 1 — tool call `say_hello` | `65d60497670bec5c5b67859643852fc6` | [Ảnh trace có span `say_hello`](../../submission/evidence/CP1/cp1-example1-tool-span.png) |
| Example 2 — trace có tags `google-adk`, `cookbook` | `144eeae3433c536a832180819c35f413` | [Ảnh trace có tags](../../submission/evidence/CP1/cp1-example2-named-trace-tags.png) |
| Example 3 — workflow researcher → writer | `af4c194c129fe630a38d14d0f26a4b4e` | [Ảnh hai agent và các lần gọi model](../../submission/evidence/CP1/cp1-example3-research-pipeline.png) |
| Example 4 — score user feedback | `f8de10ff19d9ae2d77a609c09588600e` | [Ảnh trace `adk-request`, score `user-feedback: 1.00`](../../submission/evidence/CP1/cp1-example4-user-feedback-score.png) |

Example 2 dùng `run_async()` để chạy agent trong async context. Nhờ vậy OTel context được giữ khi ADK thực thi và các thuộc tính do `propagate_attributes` đặt có thể gắn vào trace. Ảnh Example 2 cho thấy hai tags `google-adk` và `cookbook`.

**Kết quả chạy:** script chạy hết bốn ví dụ; Example 3 in đầu ra của researcher và writer; Example 4 in trace ID `f8de10ff19d9ae2d77a609c09588600e`. Lần chạy trước từng gặp giới hạn Gemini 429 và khác biệt cú pháp `Workflow.edges`; sau đó CP1 chạy thành công qua endpoint OpenAI-compatible với LiteLLM.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a` (registry v1, model `logix-mini`).
- Dataset: `ds-80c913e82a`, 20 ticket, judge coverage 100%.
- Trường trong digest: `model`, `params`, `prompt`, `tools`, vì chúng quyết định hành vi trợ lý. Metadata như `name`, `description`, `commit_message` không nằm trong digest vì không thay đổi hành vi. JSON được chuẩn hóa theo thứ tự key để digest không đổi chỉ vì thứ tự khai báo khác nhau.
- Metric baseline từ [`eval-v1-417e8368.json`](../../submission/reports/eval-v1-417e8368.json): score `71.67%`; category accuracy `90%`; priority accuracy `70%`; escalate accuracy `55%`; JSON hợp lệ `100%`; tool error `0%`; p95 latency `1082.3 ms`; cost/item `$0.000064`.
- Field yếu nhất là `escalate` (55%). Hai ví dụ sai trong report: ticket `T008`, output dự đoán `escalate=true` trong khi nhãn đúng là `false`, trace `4493c542bdb3dff4afce958b677fbe42`; ticket `T010`, output cũng dự đoán `escalate=true` trong khi nhãn đúng là `false`, trace `91abda41a0df7643dd4823e92dd6dd9c`. Có thể mở hai trace này trong Langfuse theo trace ID.
- Nếu sửa `v1.yaml` sau khi đăng ký, CLI sẽ tính digest mới và dừng khi thấy digest không khớp registry; `eval --label production` không chạy trên file đã bị sửa. Đây là điều cần có để version đã phát hành luôn trỏ tới đúng nội dung cấu hình cũ; muốn thay đổi phải tạo bundle/version mới.

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: chạy `eval --bundle release/bundles/v1.yaml --limit 10`, sau đó gate report đó với baseline `eval-v1-417e8368.json`. Kết quả `INCONCLUSIVE` vì candidate chỉ có 10 mẫu, thấp hơn `min_samples: 15`; log: [`gate-inconclusive.txt`](../../submission/evidence/CP3/gate-inconclusive.txt), report: [`gate-inconclusive.json`](../../submission/reports/gate-inconclusive.json).
- Lần thử với bundle `scratch/`: đổi temperature từ `0.2` lên `1.0` trong `scratch/v1-temp.yaml`; candidate có digest `sha256:1d133cb06a51e266`, 20 mẫu và coverage 100%. Kết quả `FAIL`: `score_drop` là `0.0500`, vượt ngưỡng `0.0200`. Bốn check còn lại đạt: JSON hợp lệ `1.0000 >= 0.95`, tool error `0.0000 <= 0.05`, p95 latency ratio `1.0000 <= 1.3`, cost ratio `1.0000 <= 2.0`. Score giảm từ baseline `71.67%` xuống `66.67%`; log: [`gate-temp.txt`](../../submission/evidence/CP3/gate-temp.txt), report: [`gate-temp.json`](../../submission/reports/gate-temp.json).
- `INCONCLUSIVE` nghĩa là chưa đủ bằng chứng để quyết định, còn `FAIL` nghĩa là đã đủ mẫu/coverage nhưng một hay nhiều check vi phạm policy. Không thể coi `INCONCLUSIVE` là PASS vì thiếu dữ liệu không chứng minh candidate an toàn.
- `score_drop` được so với production baseline để phát hiện regression so với chất lượng đang chạy. Trong lần này candidate giảm 5 điểm phần trăm, lớn hơn mức giảm tối đa 2 điểm phần trăm cho phép, dù các metric latency và cost không đổi.

## 5. CP4 — Candidate và phát hành

- Trong `v2.yaml`, bổ sung quy tắc escalation để phân biệt ticket cần xử lý khẩn cấp/đơn hỏng/giao trễ nghiêm trọng/cần nhân viên can thiệp với câu hỏi thông tin chung. Thay đổi nhắm vào field yếu nhất ở CP2 là `escalate`.
- Kết quả CI local so với baseline production (20 ticket, cùng dataset `ds-80c913e82a`):

| Metric | v1 | v2 |
|---|---|---|
| score | 71.7% | 81.7% |
| category / priority / escalate | 90% / 70% / 55% | 90% / 70% / 85% |
| p95 latency | 1082 ms | 1110 ms |
| cost / item | $0.000064 | $0.000074 |

- Đánh đổi cost/latency so với giới hạn trong policy: p95 tăng khoảng 2.51% (ratio `1.0251`, dưới giới hạn `1.3`); cost/item tăng khoảng 15.62% (ratio `1.1562`, dưới giới hạn `2.0`). Score tăng 10 điểm phần trăm; cả năm check gate đều PASS.
- Release `paused` và `promoted`: release ID, đường dẫn evidence:
- Link PR có check `eval-gate` xanh:
- So sánh trace v1 và v2 trên cùng một ticket (trace ID):

## 6. CP5 — Báo cáo sự cố hotfix

- Timeline (giờ, sự kiện, release ID):
- Thay đổi trong hotfix (`diff` với v2):
- Nguyên nhân gốc và chuỗi bằng chứng:
- Nếu policy chỉ có ngưỡng tuyệt đối, lỗi này có bị bắt không? (dẫn số):
- Override: reason, ticket. Override nên được kiểm soát thế nào:
- Rollback: lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code:
- Phòng ngừa:
- Link PR có check `eval-gate` đỏ: 

## 7. Bonus

- B1 — Canary:
- B2 — Drift:

## 8. Khó khăn và cách xử lý

- CP1 ban đầu gặp lỗi quota 429 và cấu hình cạnh workflow chưa khớp API ADK đã cài. Sau khi điều chỉnh cấu hình, script chạy hết bốn ví dụ. Không ghi API key trong báo cáo.

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md`:
- Điều học được nhiều nhất:

## 10. Tài liệu tham khảo



