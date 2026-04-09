# AI Product Canvas — NhomB5-C401

---

## Canvas

|   | Value | Trust | Feasibility |
|---|-------|-------|-------------|
| **Câu hỏi guide** | User nào? Pain gì? AI giải quyết gì mà cách hiện tại không giải được? | Khi AI sai thì user bị ảnh hưởng thế nào? User biết AI sai bằng cách nào? User sửa bằng cách nào? | Cost bao nhiêu/request? Latency bao lâu? Risk chính là gì? |
| **Trả lời** | **User chính:** (1) người mua xe lần đầu, (2) chủ xe cần đặt lịch bảo dưỡng, (3) team CSKH/marketing VinFast. **Pain:** thông tin phân tán, phản hồi chậm, khó so sánh dòng xe, khó tổng hợp review thủ công. **AI value:** chatbot trả lời nhanh 24/7, gợi ý xe theo nhu cầu/ngân sách, hướng dẫn bảo dưỡng và đặt lịch; dashboard tóm tắt xu hướng review để team xử lý vấn đề sớm. | Sai gợi ý có thể gây mua nhầm, đặt lịch sai nhu cầu, hoặc tư vấn kỹ thuật sai. Cần hiển thị rõ mức độ tự tin, trích nguồn thông tin, và luôn có fallback "nói chuyện với tư vấn viên". User sửa được câu trả lời/sửa lịch trong 1-2 bước. | MVP sử dụng RAG từ knowledge base (catalog xe, chính sách bảo hành, bảng giá, FAQ) + model phân loại sentiment review. Chi phí ước tính API và hạ tầng trong ngưỡng pilot; latency mục tiêu < 4 giây/câu hỏi. Rủi ro: dữ liệu chưa cập nhật, hallucination, review bias. |

---

## Automation hay augmentation?

- [ ] Automation — AI làm thay, user không can thiệp
- [x] Augmentation — AI gợi ý, user quyết định cuối cùng

**Justify:** Augmentation vì quyết định mua xe và xử lý kỹ thuật bảo dưỡng có tác động lớn; AI nên đề xuất và giải thích, còn user/nhân viên ra quyết định cuối.

---

## Learning signal

| # | Câu hỏi | Trả lời |
|---|---------|---------|
| 1 | User correction đi vào đâu? | Log reject/sửa gợi ý xe, sửa lịch hẹn, escalation sang người thật; đưa vào kho huấn luyện prompt + cập nhật FAQ/RAG chunk. |
| 2 | Product thu signal gì để biết tốt lên hay tệ đi? | Tỷ lệ câu hỏi giải quyết trong 1 lần, tỷ lệ user chấp nhận gợi ý, tỷ lệ chuyển sang human handoff, CSAT sau hỏi đáp/đặt lịch. |
| 3 | Data thuộc loại nào? | [x] User-specific, [x] Domain-specific, [x] Real-time, [x] Human-judgment. |

**Có marginal value không?** Có. Dữ liệu correction theo bối cảnh xe điện tại Việt Nam (dòng xe, trạm sạc, vấn đề sau bán) có giá trị cao và không dễ sao chép.

