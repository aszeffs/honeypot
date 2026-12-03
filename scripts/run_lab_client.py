import argparse
import secrets
import time

import paramiko
from paramiko.ssh_exception import AuthenticationException


def main():
    parser = argparse.ArgumentParser(
        description="Generate one synthetic SSH session against the isolated Cowrie VM."
    )
    parser.parse_args()

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            "192.168.56.10",
            port=2222,
            username="root",
            password=secrets.token_urlsafe(24),
            allow_agent=False,
            look_for_keys=False,
            timeout=8,
            banner_timeout=8,
            auth_timeout=8,
        )
        channel = client.invoke_shell(width=80, height=24)
        time.sleep(0.25)
        channel.send("whoami\n")
        time.sleep(0.25)
        channel.send("exit\n")
        channel.close()
        print("Created one synthetic Cowrie session with a command input.")
    except AuthenticationException:
        print("Created one synthetic Cowrie session; the emulated login was rejected.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
