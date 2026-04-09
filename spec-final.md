# SPEC — AI Product Hackathon

**Nhóm:** NhomB5-C401  
**Thành viên:** Trần Gia Khánh 2A202600293, Nguyễn Lâm Tùng 2A202600173

**Track:** [x] VinFast · [ ] Vinmec · [ ] VinUni-VinSchool · [ ] XanhSM · [ ] Open  
**Problem statement (1 câu):** Khách hàng cần mua xe VinFast hoặc đặt lịch bảo dưỡng thường phải tìm thông tin qua nhiều kênh, mất thời gian và dễ rơi bỏ giữa chừng; AI chatbot có thể tư vấn xe phù hợp nhu cầu, hỗ trợ đặt hẹn bảo dưỡng, đồng thời phân tích review để cải thiện chất lượng vận hành.

---

## 1. AI Product Canvas

|   | Value | Trust | Feasibility |
|---|-------|-------|-------------|
| **Câu hỏi** | User nào? Pain gì? AI giải gì? | Khi AI sai thì sao? User sửa bằng cách nào? | Cost/latency bao nhiêu? Risk chính? |
| **Trả lời** | **User chính:** (1) người mua xe lần đầu, (2) chủ xe cần đặt lịch bảo dưỡng, (3) team CSKH/marketing VinFast. **Pain:** thông tin phân tán, phản hồi chậm, khó so sánh dòng xe, khó tổng hợp review thủ công. **AI value:** chatbot trả lời nhanh 24/7, gợi ý xe theo nhu cầu/ngân sách, hướng dẫn bảo dưỡng và đặt lịch; dashboard tóm tắt xu hướng review để team xử lý vấn đề sớm. | Sai gợi ý có thể gây mua nhầm, đặt lịch sai nhu cầu, hoặc tư vấn kỹ thuật sai. Cần hiển thị rõ mức độ tự tin, cảnh báo đây là dữ liệu mô phỏng, và luôn có fallback "nói chuyện với tư vấn viên". User sửa được câu trả lời/sửa lịch trong 1-2 bước. | MVP dùng mock data do nhóm tự tạo (danh mục xe mẫu, bảng giá mẫu, kịch bản bảo dưỡng mẫu, review mẫu) + logic rule-based đơn giản. Chi phí hạ tầng thấp, latency mục tiêu < 4 giây/câu hỏi. Rủi ro chính: độ sát thực tế của dữ liệu mẫu còn hạn chế, dễ lệch so với vận hành thật. |

**Automation hay augmentation?** [ ] Automation · [x] Augmentation  
Justify: Quyết định mua xe và xử lý kỹ thuật bảo dưỡng có tác động lớn, AI nên đề xuất và giải thích, còn user/nhân viên ra quyết định cuối.

**Learning signal:**

1. User correction đi vào đâu? Log reject/sửa gợi ý xe, sửa lịch hẹn, escalation sang người thật; đưa vào kho test nội bộ để tinh chỉnh prompt và cập nhật bộ dữ liệu mẫu.  
2. Product thu signal gì để biết tốt lên hay tệ đi? Tỷ lệ câu hỏi giải quyết trong 1 lần, tỷ lệ user chấp nhận gợi ý, tỷ lệ chuyển sang human handoff, CSAT sau hỏi đáp/đặt lịch.  
3. Data thuộc loại nào? [x] User-specific · [x] Domain-specific · [x] Real-time · [x] Human-judgment  
   Có marginal value không? Có. Dữ liệu correction theo bối cảnh xe điện tại Việt Nam (dòng xe, trạm sạc, vấn đề sau bán) có giá trị cao, đối thủ không dễ có dữ liệu nội bộ giống hệt.

---

## 2. User Stories — 4 paths

### Feature: Tư vấn mua xe theo nhu cầu/ngân sách

**Trigger:** User mở chat và nhập nhu cầu mua xe.

| Path | Câu hỏi thiết kế | Mô tả |
|------|-------------------|-------|
| Happy — AI đúng, tự tin | User thấy gì? Flow kết thúc ra sao? | User: "Tôi cần xe đi làm 40km/ngày, ngân sách 700 triệu." Bot gợi ý 2-3 mẫu phù hợp, so sánh tổng chi phí sở hữu, đề xuất test drive. User bấm "Đặt lịch lái thử" và hoàn tất trong cùng màn hình chat. |
| Low-confidence — AI không chắc | System báo "không chắc" bằng cách nào? User quyết thế nào? | Nếu thông tin đầu vào mơ hồ hoặc mẫu xe cân nhắc quá nhiều biến, bot hiện "Tôi chưa đủ tự tin", đưa 2 hướng lựa chọn và yêu cầu bổ sung thông tin (mục sử dụng, tầm giá). |
| Failure — AI sai | User biết AI sai bằng cách nào? Recover ra sao? | Bot đưa gợi ý xe không phù hợp ngân sách/nhu cầu. User bấm "Câu trả lời này chưa đúng", chọn lý do, bot tạo gợi ý mới ngay trong phiên chat. |
| Correction — user sửa | User sửa bằng cách nào? Data đó đi vào đâu? | User sửa lại tiêu chí (giá tối đa, số chỗ, nhu cầu sạc), correction được ghi log để cập nhật prompt routing và bổ sung dữ liệu mẫu liên quan. |

### Feature: Hỗ trợ đặt lịch bảo dưỡng

**Trigger:** User cần đặt lịch bảo dưỡng hoặc hỏi mốc bảo dưỡng.

| Path | Câu hỏi thiết kế | Mô tả |
|------|-------------------|-------|
| Happy — AI đúng, tự tin | User thấy gì? Flow kết thúc ra sao? | Bot đưa mốc bảo dưỡng đúng theo km/thời gian và đề xuất slot trống. User chọn khung giờ/showroom và xác nhận thành công. |
| Low-confidence — AI không chắc | System báo "không chắc" bằng cách nào? User quyết thế nào? | User hỏi trường hợp không rõ: "Xe tôi nghe tiếng lạ ở tốc độ cao." Bot hiện "Tôi chưa đủ tự tin", đề xuất 2 hướng kiểm tra ban đầu + nút "Nói với cố vấn kỹ thuật". UI show disclaimer không thay thế chẩn đoán tại xưởng. |
| Failure — AI sai | User biết AI sai bằng cách nào? Recover ra sao? | Bot đề xuất lịch bảo dưỡng không đúng mốc km/năm sử dụng. User báo sai, bot đưa phương án sửa ngay; nếu gặp lỗi 2 lần liên tiếp thì ưu tiên handoff cho nhân viên. |
| Correction — user sửa | User sửa bằng cách nào? Data đó đi vào đâu? | User sửa mốc km, biển số, showroom hoặc khung giờ. Correction log cập nhật dữ liệu profile và thông tin để cải thiện logic đặt lịch. |

### Feature: Phân tích review hỗ trợ team CSKH/marketing

**Trigger:** Team CSKH/marketing cần tổng hợp review theo tuần.

| Path | Câu hỏi thiết kế | Mô tả |
|------|-------------------|-------|
| Happy — AI đúng, tự tin | User thấy gì? Flow kết thúc ra sao? | Dashboard tổng hợp sentiment, top issue, xu hướng theo dòng xe; team xác nhận ưu tiên xử lý trong ngày. |
| Low-confidence — AI không chắc | System báo "không chắc" bằng cách nào? User quyết thế nào? | Với review mơ hồ/mai mỉa, hệ thống gắn nhãn confidence thấp và đưa vào hàng chờ human review trước khi tổng hợp. |
| Failure — AI sai | User biết AI sai bằng cách nào? Recover ra sao? | Topic extraction sai làm team ưu tiên nhầm vấn đề. Team có thể sửa nhãn topic/sentiment trực tiếp trên dashboard và rerun báo cáo. |
| Correction — user sửa | User sửa bằng cách nào? Data đó đi vào đâu? | Nhân viên gắn lại sentiment/topic và root cause; nhãn sửa được lưu để cải thiện classifier và rule post-processing. |

---

## 3. Eval metrics + threshold

**Optimize precision hay recall?** [x] Precision · [ ] Recall  
Tại sao? Bài toán tư vấn mua xe và đặt lịch cần ưu tiên đề xuất đúng và có thể thực hiện ngay; false positive cao dễ gây mất niềm tin, tăng handoff và tăng chi phí vận hành.  
Nếu sai ngược lại thì chuyện gì xảy ra? Nếu ưu tiên recall quá mức, bot trả lời rộng và nhiều đề xuất sai, user phải sửa nhiều lần và dễ bỏ dùng hệ thống.

| Metric | Threshold | Red flag (dừng khi) |
|--------|-----------|---------------------|
| Intent routing accuracy (mua xe/bảo dưỡng/bảo hành/giá cả/khác) | >= 92% | < 85% trong 1 tuần |
| Answer consistency rate (khớp bộ dữ liệu mẫu đã duyệt) | >= 90% | < 80% trong 1 tuần |
| Escalation appropriateness precision (handoff đúng trường hợp) | >= 85% | < 75% trong 1 tuần |
| Task completion rate — đặt lịch lái thử | >= 35% trên user có ý định mua | < 25% trong 2 tuần |
| Task completion rate — đặt lịch bảo dưỡng | >= 45% trên user có nhu cầu | < 35% trong 2 tuần |
| CSAT sau phiên chat | >= 4.2/5 | < 3.8/5 trong 2 tháng liên tiếp |
| Sentiment/topic tagging accuracy trên bộ test nội bộ | >= 85% | < 75% trong 2 đợt đánh giá liên tiếp |

---

## 4. Top 3 failure modes

| # | Trigger | Hậu quả | Mitigation |
|---|---------|---------|------------|
| 1 | Hallucination thông số xe/chính sách bảo hành khi câu hỏi vượt ngoài phạm vi mock data | User nhận thông tin sai, quyết định mua nhầm, mất niềm tin vào chatbot | Giới hạn phạm vi câu trả lời theo danh mục dữ liệu mẫu; nếu ngoài phạm vi thì trả lời "chưa có dữ liệu" + đề xuất handoff; luôn hiển thị đây là bản demo |
| 2 | Thông tin hết hạn (giá, ưu đãi, lịch showroom/bảo dưỡng) do dữ liệu cập nhật chậm | Đặt lịch/ra quyết định dựa trên thông tin cũ, gây thất bại giao dịch | Đồng bộ dữ liệu hằng ngày; gắn timestamp "cập nhật lúc ..."; cảnh báo và yêu cầu xác nhận lại khi qua ngưỡng thời gian |
| 3 | Tư vấn sai mức độ nghiêm trọng lỗi kỹ thuật (phanh, pin, đèn cảnh báo) | Bỏ sót rủi ro an toàn, chậm xử lý sự cố nghiêm trọng | Safety trigger theo keyword/intent để escalate ngay cho kỹ thuật viên; hiện disclaimer không thay thế chẩn đoán tại xưởng |

---

## 5. ROI 3 kịch bản

**Giả định chung:** 10,000 phiên chat/tháng; 30% liên quan mua xe, 50% bảo dưỡng/hỗ trợ sau bán, 20% khác; cost trung bình 900-1,200 VND/lượt (LLM + embedding + hạ tầng cơ bản).

|   | Conservative | Realistic | Optimistic |
|---|-------------|-----------|------------|
| **Assumption** | Tỷ lệ giải quyết không cần người: 20% | Tỷ lệ giải quyết không cần người: 35% | Tỷ lệ giải quyết không cần người: 50% |
| **Cost** | Chi phí vận hành AI: 12,000,000 VND/tháng | Chi phí vận hành AI: 14,000,000 VND/tháng | Chi phí vận hành AI: 18,000,000 VND/tháng |
| **Benefit** | Tiết kiệm 120 giờ CSKH/tháng, giá trị 24,000,000 VND | Tiết kiệm 260 giờ CSKH/tháng, giá trị 52,000,000 VND | Tiết kiệm 420 giờ CSKH/tháng, giá trị 84,000,000 VND |
| **Net** | +12,000,000 VND/tháng | +38,000,000 VND/tháng | +66,000,000 VND/tháng |

**Kill criteria:** Dừng/đổi hướng nếu 2 tháng liên tiếp `Net value < 0` hoặc `CSAT < 3.8` dù đã tối ưu prompt và bộ dữ liệu mẫu.

---

## 6. Mini AI spec (1 trang)

### Product scope (MVP)
MVP tập trung vào 3 khả năng: (1) tư vấn mua xe theo nhu cầu/ngân sách, (2) hỗ trợ đặt lịch lái thử/bảo dưỡng, (3) dashboard sentiment + top issues từ review. Kênh ưu tiên là web chat widget; Zalo OA là tùy chọn mở rộng nếu kịp tiến độ.

### Users và value proposition
Người mua xe và chủ xe cần một điểm chạm duy nhất để nhận thông tin nhanh, đúng ngữ cảnh và có hành động tiếp theo ngay lập tức. Team CSKH/marketing cần góc nhìn tổng hợp để phát hiện vấn đề chất lượng sớm hơn cách đọc review thủ công.

### AI architecture đề xuất
- LLM cho hỏi đáp theo prompt cố định và bộ dữ liệu mẫu do nhóm tự tạo.
- Rule-based intent routing đơn giản cho các luồng chính: tư vấn mua xe, đặt lịch bảo dưỡng, phân tích review.
- Dashboard review dùng nhãn mẫu và thống kê cơ bản để mô phỏng insight cho team CSKH/marketing.

### Input/Output
- **Input:** câu hỏi user, profile cơ bản (nếu được đồng ý), dữ liệu xe và lịch sử bảo dưỡng, review text đã thu thập.
- **Output:** câu trả lời có nguồn, đề xuất hành động (đặt lịch/gọi tư vấn), nhãn sentiment-topic và top issue theo tuần.

### Non-functional requirements
- P95 latency < 4s cho Q&A thông thường.
- Uptime >= 99% trong giờ hành chính.
- Logging đầy đủ để audit và cải tiến model.
- Bảo mật: ẩn danh PII trong logs, phân quyền dashboard theo vai trò.

### Quality targets
Hệ thống ưu tiên precision trong tư vấn/đề xuất hành động để giảm false positive. Mục tiêu MVP: intent routing >= 92%, answer consistency >= 90%, escalation precision >= 85%, CSAT >= 4.2/5.

### Risk management
Rủi ro chính: hallucination, dữ liệu mẫu chưa sát thực tế, bias trong review mẫu, và over-trust vào AI demo. Giải pháp: giới hạn rõ phạm vi demo, gắn nhãn "mock data", ưu tiên câu trả lời an toàn khi không chắc, và fallback sang tư vấn viên/hotline trong mọi phiên chat.

### Data flywheel và experiment plan (2-3 tuần)
Mỗi correction từ user/nhân viên được ghi log thành learning signal để cải thiện prompt, mở rộng bộ dữ liệu mẫu, và tinh chỉnh rule routing.  
Tuần 1: dựng KB + prompt baseline, test 100 câu hỏi mẫu.  
Tuần 2: thêm fallback và handoff flow; đo metric v1.  
Tuần 3: pilot nhỏ với user thật, so sánh trước/sau về CSAT và completion rate.

---

## 7. Agent flow (Mermaid)

```mermaid
flowchart TD
    A[User nhập câu hỏi] --> B[Preprocess input<br/>chuẩn hóa text + kiểm tra từ khóa an toàn]
    B --> C[Rule-based intent routing]

    C -->|Tư vấn mua xe| D[Agent tư vấn xe<Lbr/>dùng prompt + mock data xe]
    C -->|Đặt lịch bảo dưỡng| E[Agent đặt lịch<br/>dùng prompt + mock data lịch]
    C -->|Phân tích review| F[Agent phân tích review<br/>tag sentiment/topic từ dữ liệu mẫu]
    C -->|Không rõ intent| G[Fallback hỏi lại<br/>thu thêm thông tin]

    D --> H{Đủ tự tin?}
    E --> I{Đủ tự tin?}
    F --> J{Đủ tự tin?}

    H -->|Có| K[Trả lời + gợi ý hành động]
    H -->|Không| L[Đưa lựa chọn an toàn + đề xuất gặp tư vấn viên]

    I -->|Có| M[Trả lời + xác nhận lịch]
    I -->|Không| N[Đưa bước kiểm tra cơ bản + handoff]

    J -->|Có| O[Hiển thị insight review trên dashboard]
    J -->|Không| P[Đưa vào hàng chờ review thủ công]

    G --> Q{User bổ sung đủ thông tin?}
    Q -->|Có| C
    Q -->|Không| R[Chuyển hotline/tư vấn viên]

    K --> S[Thu feedback/correction]
    L --> S
    M --> S
    N --> S
    O --> S
    P --> S
    R --> S

    S --> T[Log hội thoại + nhãn lỗi + kết quả]
    T --> U[Cập nhật prompt/rule + mở rộng mock data]
```

