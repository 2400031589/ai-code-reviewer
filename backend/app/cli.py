import getpass
import sys

from app.db import init_db
from app.services import auth


def main(argv: list[str]) -> int:
    init_db()

    if argv == ["set-password"]:
        password = getpass.getpass("New owner password (at least 10 characters): ")
        if len(password) < 10:
            print("Password too short. Use at least 10 characters.")
            return 1
        if password != getpass.getpass("Repeat password: "):
            print("Passwords do not match.")
            return 1
        auth.set_owner_password(password)
        print("Owner password saved.")
        return 0

    if argv == ["list-devices"]:
        for device in auth.list_devices():
            print(f"{device['status']:9} {device['device_id']}  {device['label']}  {device['client_ip']}")
        return 0

    if len(argv) == 2 and argv[0] == "approve-device":
        auth.set_device_status(argv[1], "approved")
        print(f"Approved {argv[1]}")
        return 0

    print("Usage:")
    print("  python -m app.cli set-password")
    print("  python -m app.cli list-devices")
    print("  python -m app.cli approve-device <device_id>")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))