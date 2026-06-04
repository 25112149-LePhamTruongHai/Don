from excel_manager import ExcelManager
from service import AssignmentService

def main():
    print("=== BẮT ĐẦU CHẠY THỬ NGHIỆM HỆ THỐNG ===")
    
    # 1. Test chiều IMPORT: Đọc dữ liệu từ file Excel vào hệ thống OOP
    print("\n[Bước 1] Đang đọc file Excel...")
    try:
        danh_sach_cb = ExcelManager.import_can_bo("Danh_Sach_Can_Bo.xlsx")
        danh_sach_lich = ExcelManager.import_lich_thi("Lich_Thi_Tho.xlsx")
        print(f"-> Import thành công {len(danh_sach_cb)} cán bộ và {len(danh_sach_lich)} ca thi.")
    except Exception as e:
        print(f"-> LỖI khi import: {e}")
        return

    # 2. Test CORE LOGIC: Chạy thuật toán tự động phân công của bạn Core
    print("\n[Bước 2] Đang chạy thuật toán tự động phân công...")
    warnings = AssignmentService.auto_assign(danh_sach_lich, danh_sach_cb)
    
    if warnings:
        print("-> Cảnh báo trong quá trình phân công:")
        for w in warnings:
            print(f"   ! {w}")
    else:
        print("-> Thuật toán chạy mượt mà, không có cảnh báo thiếu người!")

    # 3. Test chiều EXPORT: Xuất kết quả ra file Excel mới
    print("\n[Bước 3] Đang xuất file Excel kết quả và thống kê...")
    try:
        ExcelManager.export_ket_qua_phan_cong(danh_sach_lich, "Ket_Qua_Phan_Cong.xlsx")
        ExcelManager.export_thong_ke_kinh_phi(danh_sach_lich, danh_sach_cb, "Thong_Ke_Kinh_Phi.xlsx")
        print("\n=== THỬ NGHIỆM HOÀN TẤT THÀNH CÔNG! ===")
        print("Cậu hãy kiểm tra 2 file Excel mới tinh vừa sinh ra trong thư mục nhé!")
    except Exception as e:
        print(f"-> LỖI khi export: {e}")

if __name__ == "__main__":
    main()