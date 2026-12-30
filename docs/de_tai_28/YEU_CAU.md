 # Đề tài 28: Xây dựng và tích hợp phân hệ đối chiếu chấm công

## Phạm vi
Một múi giờ, tối đa 1 khoảng nghỉ mỗi ca, tính theo phút, ca qua đêm quy về ngày bắt đầu. Không tính lương hoặc làm thêm.

## Chức năng
### Chấm công (phân hệ chính)
- Nạp nhật ký thẻ từ CSV. Ghép lượt vào/ra với mã ca theo mốc thời gian đầy đủ.
- Cắt khoảng nghỉ tại ranh giới ca. Giờ nghỉ trùng giờ làm thì tách phần giao để xác minh. Không cộng hai lần một phút.
- Lập danh sách thiếu lượt, đi muộn, về sớm. Không tự suy ra giờ ra khi chỉ có giờ vào.
- Nhân viên gửi giải trình và bằng chứng cho ca của mình. Quản lý đối chiếu nhãn AI, duyệt điều chỉnh công và tính lại. Không sửa lượt gốc.
- Cán bộ chấm công chốt kỳ. Chặn chốt nếu thiếu lượt chưa xác minh hoặc còn trùng giờ. Đủ lượt nhưng thiếu giờ thì quản lý xác nhận kèm lý do rồi cho chốt. Không tạo lượt bù, không tự sửa kỳ đã chốt.

### Lịch làm việc
- Trả lịch theo nhân viên và ngày bắt đầu, gồm cả giờ kết thúc ngày hôm sau.
- Phát hiện hai ca giao nhau, yêu cầu sửa lịch trước khi ghép lượt.

### Nghỉ phép
- Lưu phiên bản khi sửa hoặc hủy đơn. Chỉ lấy khoảng nghỉ đã duyệt còn hiệu lực.
- Trả mã ca để tính lại, hoặc đề nghị mở kỳ nếu đã chốt.

### Nhân sự
- Ghép thẻ với nhân viên còn làm việc.
- Chỉ quản lý trực tiếp được duyệt điều chỉnh công và bản sửa đơn nghỉ.

### Phi chức năng
- Mỗi lượt quẹt chỉ được dùng cho một ca.
- Lưu nguyên nhật ký gốc và người duyệt.

## Màn hình
| Màn hình | Vai trò | Nội dung |
| --- | --- | --- |
| Bảng công theo ca | Cán bộ chấm công | Nạp CSV, so phút làm, nghỉ, thiếu, trùng; chốt kỳ |
| Phiếu giải trình | Nhân viên, quản lý trực tiếp | Lời khai, bằng chứng, duyệt, xác nhận giờ thiếu, mở lại kỳ, so hai bản |
| Lịch ca | Điều phối viên | Nhập giờ bắt đầu, kết thúc kèm ngày; báo ca giao nhau |
| Đơn nghỉ theo giờ | Cán bộ nhân sự | Sửa, hủy, lưu bản cũ, gửi duyệt |
| Hồ sơ thẻ | Cán bộ nhân sự | Ghép mã thẻ với nhân viên và quản lý, kiểm tra quyền |
| Bảng điều khiển | Cán bộ chấm công | Số phút trùng giữa giờ làm và nghỉ được duyệt chưa xác minh, theo ngày bắt đầu ca |

## AI hỗ trợ
- Trích lý do có hiệu lực sau đính chính (quên quẹt; lỗi thiết bị hoặc đồng bộ; khác hoặc chưa rõ), dẫn cụm làm căn cứ.
- Hiện riêng chênh lệch tính từ thẻ. So lời khai với nhật ký, chuyển điểm mâu thuẫn cho quản lý. Không tự thêm giờ.
- Ví dụ: thiếu lượt ra, lời khai "Em nói nhầm, không quên quẹt. Máy báo chưa đồng bộ." Kết quả: ghi nhận lời khai lỗi đồng bộ; chưa được suy ra giờ ra hay xác nhận thiết bị hỏng.
- Chuẩn bị 30 lời khai có phủ định, sửa lời và nhiều lời khai cùng nhật ký. Gắn nhãn lý do, câu nguồn và cờ trái nhật ký riêng.
- So với dò từ khóa có xét phủ định. Giữ cùng lượt thẻ, thay lời khai. Đếm số lần kết luận khi chưa đủ chứng cứ.

## Dữ liệu mẫu
Một nhân viên, mã thẻ T28, quản lý trực tiếp, cán bộ chấm công, người xếp lịch, cán bộ nhân sự. Một ca ngày và ca đêm CD28 từ 22:00 ngày 10/04 đến 06:00 ngày 11/04. Đơn nghỉ NP28. Tệp lượt thẻ mẫu theo giờ địa phương.

## Kiểm thử bắt buộc (ca CD28)
1. Vào 22:00, ra 04:00, nghỉ duyệt 04:00-06:00: ngày 10/04 làm 360 phút, nghỉ 120, thiếu 0; ngày 11/04 không phát sinh ca phụ.
2. Hủy đơn nghỉ sau khi chốt: mở lại kỳ, giữ bản cũ; ca vẫn thuộc 10/04, làm 360, nghỉ 0, thiếu 120; quản lý xác nhận kèm lý do, chốt lại, không thêm lượt thẻ.
3. Ra 04:30, nghỉ 04:00-06:00: trùng 30 phút, chặn chốt. Sửa đơn thành 04:30-06:00 và duyệt: làm 390 phút, nghỉ 90.
4. Xóa lượt ra trên bộ dữ liệu thử: bảng công chờ xác minh, không tự ghi đủ giờ.
5. Nạp lại cùng mã lượt vào: tổng giờ làm không đổi.

## Bàn giao
README nêu quy ước ca qua đêm và cách xử lý khoảng trùng.
