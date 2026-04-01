#!/usr/bin/env python

import socket
import os
import subprocess
from typing import Tuple

import time


class IpoacServerUdp:
    def __init__(self):
        super().__init__()

        self.socket_addr = ("127.0.0.1", 56565)
        self.server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        self.server.bind(self.socket_addr)

        self.script_filepath = "/tmp/ansible_script.sh"

    def _create_script(self, content):
        with open(self.script_filepath, "w") as script_file:
            script_file.write(content)

        os.chmod(self.script_filepath, 0o770)

    def _execute_script(self) -> Tuple[str, str, int]:
        result = subprocess.run([self.script_filepath], capture_output=True)
        return (
            result.stdout.decode("utf-8"),
            result.stderr.decode("utf-8"),
            result.returncode,
        )

    def _receive(self):

        # get content size
        max_size = 65535
        data, address = self.server.recvfrom(max_size)
        msg_size = int(data.decode("utf-8"))

        msg_content = b""
        while True:
            data, address = self.server.recvfrom(max_size)
            msg_content += data

            if len(msg_content) >= msg_size:
                break

        msg_content = msg_content.decode("utf-8")

        self._create_script(msg_content)
        stdout, stderr, retcode = self._execute_script()

        if retcode != 0:
            print("Failed to exeucte script")
            print("-----")
            print(msg_content)
            print("-----")
            print(f"Stdout: {stdout}")
            print(f"stdout length: {len(stdout)}")
            print(f"Stderr: {stderr}")
            print(f"Return code: {retcode}")

        time.sleep(5)

        self._send(stdout, address)

    def _send(self, message, address):
        self.server.sendto(message.encode("utf-8"), address)

    def listen(self):
        while True:
            self._receive()


if __name__ == "__main__":
    server = IpoacServerUdp()
    server.listen()
