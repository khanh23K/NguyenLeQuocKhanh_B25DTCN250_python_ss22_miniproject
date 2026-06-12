import logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def show_devices(devices_list):
    logger.debug("Hiển thị danh sách thiết bị")

    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return

    print(f"{'MÃ TB':<10}{'VỊ TRÍ':<25}{'CHỈ SỐ CŨ':>15}{'CHỈ SỐ MỚI':>15}{'TRẠNG THÁI':>15}")

    for device in devices_list:
        print(
            f"{device['id']:<10}"
            f"{device['location']:<25}"
            f"{device['old_index']:>15.1f}"
            f"{device['new_index']:>15.1f}"
            f"{device['status']:>15}"
        )

def update_indices(devices_list):
    logger.debug("Cập nhật chỉ số điện")

    device_id = input("Nhập mã thiết bị cần cập nhật: ").strip().upper()

    device = None
    for item in devices_list:
        if item["id"] == device_id:
            device = item
            break

    if device is None:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        return

    while True:
        try:
            old_index = float(input("Nhập chỉ số cũ: "))

            if old_index < 0:
                raise ValueError

            break

        except ValueError:
            logger.error("Sai định dạng chỉ số cũ")
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")

    while True:
        try:
            new_index = float(input("Nhập chỉ số mới: "))

            if new_index < 0:
                raise ValueError

            if new_index < old_index:
                print("[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                continue

            break

        except ValueError:
            logger.error("Sai định dạng chỉ số mới")
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")

    device["old_index"] = old_index
    device["new_index"] = new_index

    logger.info(f"Đã check-in số liệu cho {device_id}")
    print(f"[Thành công]: Đã cập nhật chỉ số cho thiết bị {device_id}")

def trigger_overload_alert(devices_list):
    logger.debug("Kiểm tra trạng thái quá tải")

    device_id = input("Nhập mã thiết bị cần kiểm tra: ").strip().upper()

    for device in devices_list:

        if device["id"] == device_id:

            if device["status"] == "Overload":
                print("[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!")
                return

            consumption = device["new_index"] - device["old_index"]

            if consumption > 5000:
                device["status"] = "Overload"

                logger.warning(
                    f"Thiết bị {device_id} vượt ngưỡng tiêu thụ an toàn"
                )

                print(f"[Thành công]: Thiết bị {device_id} đã được chuyển sang trạng thái OVERLOAD")

            else:
                print("Thiết bị vẫn ở trạng thái Normal")

            return

    print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")

def calculate_energy_financials(devices_list):
    logger.debug(
        f"Đang tính toán chi phí cho {len(devices_list)} thiết bị"
    )

    if not devices_list:
        return (0.0, 0.0, 0.0)

    total_kwh = 0

    for device in devices_list:
        total_kwh += device["new_index"] - device["old_index"]

    unit_price = 3000

    total_money = total_kwh * unit_price

    discount_percent = 0

    if total_kwh >= 50000:
        discount_percent = 3

    final_money = total_money * (1 - discount_percent / 100)

    return (total_kwh, discount_percent, final_money)

def main():

    devices_list = [
        {
            "id": "M01",
            "location": "Mechanical Shop A",
            "old_index": 1000,
            "new_index": 6500,
            "status": "Normal"
        },
        {
            "id": "M02",
            "location": "Mechanical Shop B",
            "old_index": 3000,
            "new_index": 7000,
            "status": "Normal"
        },
        {
            "id": "M03",
            "location": "Mechanical Shop C",
            "old_index": 2000,
            "new_index": 12000,
            "status": "Normal"
        }
    ]

    while True:

        try:
            choice = int(input("""
========= SMART ENERGY MONITOR =========
1. Xem danh sách thiết bị
2. Cập nhật chỉ số điện
3. Kích hoạt cảnh báo quá tải
4. Tính chi phí năng lượng
5. Thoát

Nhập lựa chọn của bạn:
"""))

            match choice:

                case 1:
                    show_devices(devices_list)

                case 2:
                    update_indices(devices_list)

                case 3:
                    trigger_overload_alert(devices_list)

                case 4:
                    total_kwh, discount, total_money = calculate_energy_financials(devices_list)

                    print("\n===== BÁO CÁO NĂNG LƯỢNG =====")
                    print(f"Tổng điện tiêu thụ: {total_kwh:.1f} kWh")
                    print(f"Chiết khấu: {discount}%")
                    print(f"Tổng tiền sau chiết khấu: {total_money:,.0f} VND")

                case 5:
                    print("Thoát chương trình...")
                    break

                case _:
                    print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")

        except ValueError:
            logger.error("Sai kiểu dữ liệu menu")
            print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")


if __name__ == "__main__":
    main()