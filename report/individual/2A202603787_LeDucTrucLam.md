# Báo cáo cá nhân · Day26 Release gate — HoVaTen-MSSV

Đổi tên file theo quy tắc `MSSV_HoTen.md`, ví dụ `20241234_NguyenVanAn.md`.

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Lê Đức Trúc Lâm
- MSSV (trùng `student.yaml`): 2A202603787
- Email: 26ai.lamldt@vinuni.edu.vn
- Link repository: https://github.com/truclamld/K5-Track2-DAY26-LeDucTrucLam-2A202603787-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy `eval`):
- Hệ điều hành / Python: macOS 27 Golden Gate, Python 3.13.2

## 2. CP1 — Trace agent ADK

### Trace Example 1 (span tool), Example 2 (tên/tag/metadata), Example 3 (span từng agent), Example 4 (score), mỗi trace ghi trace id + ảnh hoặc link:

```bash
Langfuse client is authenticated and ready!

=== Part 1: Google ADK + Langfuse ===

--- Example 1: Hello world agent with a tool call ---
Hello Langfuse 👋

How can I help you today?

--- Example 2: Named and filterable traces ---
Hello Langfuse 👋 How can I help you today?

--- Example 3: Multi-agent pipeline with Workflow ---
[researcher] * Langfuse is an open-source LLM engineering platform designed to help developers debug, analyze, and iterate on their generative AI applications.
* It provides comprehensive observability features, including prompt management, cost tracking, and detailed tracing of LLM inputs and outputs.
[writer] Langfuse is a friendly, open-source LLM engineering platform that helps you build better generative AI apps with comprehensive observability tools like detailed tracing, prompt management, and cost tracking.

--- Example 4: Score traces with user feedback ---
Hello Langfuse 👋 How can I help you today?
Scored trace_id: 366bb24c6c769cb04db7efbd1e7ceac8
```

**Example 1 — Agent gọi tool `say_hello`**  
Trace ID `df6c3e718266d83d7d45bbffe62ec8d1`

![Example 1 — Span say_hello trong cây trace](../../submission/evidence/cp1-trace-example1.png)

**Example 2 — Tên trace, tag và metadata**  
Trace ID `93d1d0d17fa2523defe23617099dcf8b`

![Example 2 — hello-agent-request với hai tag và metadata named-trace](../../submission/evidence/cp1-trace-named.png)

**Example 3 — Pipeline `researcher → writer`, tổng 224 token**  
Trace ID `db5d78141fc2ce29e263b6c959c929c1`

![Example 3 — Span riêng của researcher và writer](../../submission/evidence/cp1-trace-pipeline.png)

**Example 4 — Score `user-feedback = 1.00` trên `adk-request`**  
Trace ID `366bb24c6c769cb04db7efbd1e7ceac8`

![Example 4 — Score và comment The answer was helpful.](../../submission/evidence/cp1-trace-score.png)

### Vì sao Example 2 phải dùng `run_async()`:

propagate_attributes(...) đặt tên trace, tag và metadata trong context OpenTelemetry. Vòng async for chạy bên trong khối with, nên các span của agent được tạo khi context đó còn hiệu lực. Trace hello-agent-request của lần chạy cho thấy các thuộc tính này đã được ghi nhận (trace ID: `93d1d0d17fa2523defe23617099dcf8b`).

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:c21148b181b2c0b4`
- Trường nào nằm trong digest, trường nào không, vì sao: model, params, prompt, tools nằm trong digest vì chúng quyết định hành vi của bundle. name, description và commit_message là metadata mô tả nên bị bỏ qua.
- Metric baseline v1 (score và từng field, json_valid, tool_error, p95, cost): 20/20 ticket được chấm. Score 80%. category 90%, priority 80%, escalate 70%. JSON hợp lệ 100%, lỗi tool 0%, p95 1082,3 ms, chi phí mô phỏng 0,000064 USD/ticket.
- Field yếu nhất và 2 trace minh họa (trace id + ticket id + output sai ở đâu):

Theo kết quả, escalate là field yếu nhất, đúng 14/20 (70%). Dẫn chứng từ 2 ticket:

| Ticket | Trace ID                           | Đáp án → output  | Diễn giải                                                        | Ảnh bằng chứng                                               |
|--------|------------------------------------|------------------|------------------------------------------------------------------|--------------------------------------------------------------|
| `T008` | `6a814e0c60c32917334a9d1a29ff28a3` | `false` → `true` | Đơn giao nhầm địa chỉ, v1 chuyển cấp dư so với đáp án.           | [Ảnh Langfuse](../../submission/evidence/cp2-error-t008.png) |
| `T046` | `42ff26e7691ceb3f4096e2e686a01bff` | `true` → `false` | Đơn của khách doanh nghiệp VIP trễ 7 ngày, v1 bỏ sót chuyển cấp. | [Ảnh Langfuse](../../submission/evidence/cp2-error-t046.png) |

- Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký, và vì sao như vậy là đúng:

Khi thử đổi temperature trong file `v1.yaml`, digest bị đổi thành sha256:cc80f6641b7812a8 khác với ban đầu. Công cụ eval phát hiện digest khác nhau nên thoát với exit code 1. Nhãn production có thể trỏ sang version mới, còn v1 vẫn định danh đúng cấu hình đã đăng ký.

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: lệnh, kết quả, lý do:

Lệnh:

```bash
baseline=submission/reports/eval-v1-c21148b1.json

python src/run.py eval --bundle release/bundles/v1.yaml --limit 10 \
  --out submission/reports/eval-v1-limit10.json
  
python src/run.py gate --baseline "$baseline" \
  --candidate submission/reports/eval-v1-limit10.json \
  | tee submission/evidence/cp3-gate-inconclusive.txt
```

Bundle v1-c21148b1 được chạy với --limit 10 và so với baseline CP2 gồm 20 ticket. Candidate được chấm 10/10 ticket, coverage 100%, nhưng policy gate-v1 yêu cầu tối thiểu 15 mẫu. Gate trả INCONCLUSIVE vì thiếu mẫu.

[Link tới inconclusive log](../../submission/evidence/cp3-gate-inconclusive.txt)

- Lần thử với bundle `scratch/`: lệnh, kết quả, check nào hỏng/đạt:

Lệnh:

```bash
baseline=submission/reports/eval-v1-c21148b1.json

python src/run.py eval --bundle scratch/v1-temp.yaml \
  --out submission/reports/eval-v1-temp.json

python src/run.py gate --baseline "$baseline" \
  --candidate submission/reports/eval-v1-temp.json \
  | tee submission/evidence/cp3-gate-scratch.txt
```

Temperature được tăng từ 0.2 lên 0.3 và chạy candidate `cand-cc80f664` trên cùng 20 ticket với baseline. Coverage đạt 100% và gate trả PASS. Cả năm check đều đạt: JSON hợp lệ 100% (mức tối thiểu 95%), lỗi tool 0% (tối đa 5%), score giảm 0 điểm phần trăm (tối đa 2), P95 latency bằng 1,00× baseline (tối đa 1,30×) và chi phí bằng 1,00× baseline (tối đa 2,00×). Score của cả hai bản đều là 80%. Trong mock LLM, mức phạt accuracy chỉ bắt đầu khi temperature vượt 0.3, nên thay đổi này cho cùng kết quả trên bộ ticket đã thử.

[Link tới scratch log](../../submission/evidence/cp3-gate-scratch.txt)

- INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS:

INCONCLUSIVE (không thể kết luận) xảy ra khi gate không đủ bằng chứng để kết luận chất lượng của kết quả đầu ra, ví dụ như chỉ có 10 kết quả trong khi yêu cầu tối thiểu 15.

FAIL (thất bại) xảy ra khi gate đã đủ bằng chứng theo yêu cầu, nhưng có 1 check trong `gate.py` đã bị vi phạm (như thiểu REQUIRE_METRIC, tỉ lệ JSON hợp lệ thấp hơn mức tối thiểu 95%,...) nên gate đánh giá kết quả bị hỏng, không dùng được.

Cả 2 không được coi là PASS vì đây là các yêu cầu để candidate đi tiếp: cần đủ bằng chứng và cả năm check đều đạt

- Vì sao `score_drop` so với baseline:

Check này đo mức tụt so với bản đang chạy production. Baseline đạt 80% và policy cho phép giảm tối đa 2 điểm phần trăm, nên candidate cần đạt ít nhất 78% ở check này. Một ngưỡng tuyệt đối thấp hơn có thể cho qua một bản đã tụt chất lượng so với production. Lần thử thực tế cho 80% → 80%, tức score_drop = 0.

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2:
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | | |
| category / priority / escalate | | |
| p95 latency | | |
| cost / item | | |

- Đánh đổi cost/latency so với giới hạn trong policy:
- Release `paused` (judge-timeout) và `promoted`: release id, đường dẫn evidence:
- Link PR có check `eval-gate` xanh:
- So sánh trace v1 và v2 trên cùng một ticket (trace id):

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (giờ, sự kiện, release id): hotfix → gate chặn → override → phát hiện regression → rollback:
- **Thay đổi trong hotfix** (`diff` với v2):
- **Nguyên nhân gốc** và chuỗi bằng chứng: trường bị đổi → biểu hiện trong trace (≥ 2 trace id) → check gate hỏng (giá trị so với ngưỡng):
- **Nếu policy chỉ có ngưỡng tuyệt đối**, lỗi này có bị bắt không? (dẫn số):
- **Override:** reason, ticket. Override nên được kiểm soát thế nào:
- **Rollback:** lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code:
- **Phòng ngừa:** bạn sẽ đổi gì trong policy/quy trình:
- Link PR có check `eval-gate` đỏ:

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: test bạn tự viết kiểm tra điều gì; vì sao hash ổn định theo session_id vẫn chưa đủ: Không làm
- B2 — Drift: PSI, mức cảnh báo, metric production trên dữ liệu cao điểm thay đổi thế nào, ngưỡng cảnh báo đề xuất: Không làm

## 8. Khó khăn và cách xử lý

- Lỗi đã gặp (log đã che key), nguyên nhân, cách xử lý:

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
- Điều bạn học được nhiều nhất:

## 10. Tài liệu tham khảo

- Tài liệu đã dùng:
- Công cụ AI đã dùng, dùng cho phần nào:
