from dataclasses import dataclass

from fastapi import Request

from app.services.access import client_ip, device_label


@dataclass(frozen=True)
class Actor:
    ip: str
    device: str


def get_actor(request: Request) -> Actor:
    return Actor(
        ip=client_ip(request),
        device=device_label(request.headers.get("user-agent", "")),
    )