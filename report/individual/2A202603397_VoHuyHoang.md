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

- Digest của v1:
- Trường nào nằm trong digest, trường nào không, vì sao:
- Metric baseline v1 (score và từng field, json_valid, tool_error, p95, cost):
- Field yếu nhất và 2 trace minh họa (trace ID + ticket ID + output sai ở đâu):
- Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký, và vì sao như vậy là đúng:

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: lệnh, kết quả, lý do:
- Lần thử với bundle `scratch/`: lệnh, kết quả, check nào hỏng/đạt:
- INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS:
- Vì sao `score_drop` so với baseline:

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2:
- Metric v1 → v2:

| Metric | v1 | v2 |
|---|---|---|
| score | | |
| category / priority / escalate | | |
| p95 latency | | |
| cost / item | | |

- Đánh đổi cost/latency so với giới hạn trong policy:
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



