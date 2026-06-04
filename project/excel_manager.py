import pandas as pd
# Import các lớp từ file models và service của bạn Core Logic viết
from models import Instructor, Proctor, ExamSchedule
from service import AssignmentService

class ExcelManager:
    
    @staticmethod
    def import_can_bo(file_path: str):
        """Đọc file Excel cán bộ và trả về danh sách đối tượng Instructor/Proctor"""
        df = pd.read_excel(file_path)
        danh_sach_cb = []
        
        for _, row in df.iterrows():
            # Đọc dữ liệu từ các cột Excel (ép kiểu về string để tránh lỗi dữ liệu trống)
            p_id = str(row['MaCB']).strip()
            name = str(row['HoTen']).strip()
            phone = str(row['DienThoai']).strip()
            email = str(row['Email']).strip()
            loai_cb = str(row['LoaiCB']).strip()
            thong_tin_them = str(row['ThongTinThem']).strip()
            
            # Dựa vào loại cán bộ để khởi tạo đúng Class
            if loai_cb == "Giảng viên":
                cb = Instructor(p_id, name, phone, email, subject=thong_tin_them)
            else:
                cb = Proctor(p_id, name, phone, email, department=thong_tin_them)
                
            danh_sach_cb.append(cb)
            
        return danh_sach_cb

    @staticmethod
    def import_lich_thi(file_path: str):
        """Đọc file Excel lịch thi thô và trả về danh sách đối tượng ExamSchedule"""
        df = pd.read_excel(file_path)
        danh_sach_lich = []
        
        for _, row in df.iterrows():
            schedule = ExamSchedule(
                class_code=str(row['MaLop']).strip(),
                subject_name=str(row['TenMon']).strip(),
                date=str(row['NgayThi']).strip(),
                slot=int(row['KipThi']), # Ép kiểu về số nguyên theo yêu cầu Core Logic
                room=str(row['PhongThi']).strip(),
                student_count=int(row['SiSo']) # Ép kiểu về số nguyên để check sĩ số >= 60
            )
            danh_sach_lich.append(schedule)
            
        return danh_sach_lich

    @staticmethod
    def export_ket_qua_phan_cong(schedules: list, file_output_path: str):
        """Xuất danh sách phòng thi sau khi đã phân công ra file Excel"""
        data = []
        for s in schedules:
            # Lấy tên các cán bộ đã được add vào danh sách s.assigned_proctors
            ten_can_bo = [p.name for p in s.assigned_proctors]
            # Nối tên các cán bộ bằng dấu phẩy nếu có 2 người
            chuoi_can_bo = ", ".join(ten_can_bo) if ten_can_bo else "Chưa phân công"
            
            data.append({
                "Mã Lớp": s.class_code,
                "Tên Môn": s.subject_name,
                "Ngày Thi": s.date,
                "Kíp Thi": s.slot,
                "Phòng Thi": s.room,
                "Sĩ Số": s.student_count,
                "Cán Bộ Coi Thi": chuoi_can_bo
            })
            
        df_output = pd.DataFrame(data)
        df_output.to_excel(file_output_path, index=False)
        print(f"Đã xuất file kết quả phân công tại: {file_output_path}")

    @staticmethod
    def export_thong_ke_kinh_phi(schedules: list, proctors: list, file_output_path: str):
        """Sử dụng hàm calculate_statistics của bạn Core để xuất file kinh phí"""
        # Gọi hàm tính toán tiền từ AssignmentService của bạn kia
        stats = AssignmentService.calculate_statistics(schedules, proctors)
        
        data = []
        for p_id, info in stats.items():
            data.append({
                "Mã Cán Bộ": p_id,
                "Họ Tên": info["name"],
                "Tổng Số Kíp Coi": info["total_slots"],
                "Tổng Kinh Phí (VND)": info["total_money"]
            })
            
        df_output = pd.DataFrame(data)
        df_output.to_excel(file_output_path, index=False)
        print(f"Đã xuất file thống kê kinh phí tại: {file_output_path}")