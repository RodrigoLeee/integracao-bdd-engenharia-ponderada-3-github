EXPECTED_PROTOCOL_VERSION = "v1"
EXPECTED_CONTRACT_VERSION = "1.0.0"
EXPECTED_SERVICE_VERSION = "0.1.0"


def validate_versions(payload: dict) -> None:
    protocol = payload.get("protocolVersion")
    contract = payload.get("contractVersion")
    service = payload.get("serviceVersion")

    if protocol != EXPECTED_PROTOCOL_VERSION:
        raise ValueError(
            f"Protocol version mismatch: expected={EXPECTED_PROTOCOL_VERSION} received={protocol}"
        )

    if contract != EXPECTED_CONTRACT_VERSION:
        raise ValueError(
            f"Contract version mismatch: expected={EXPECTED_CONTRACT_VERSION} received={contract}"
        )

    if service != EXPECTED_SERVICE_VERSION:
        raise ValueError(
            f"Service version mismatch: expected={EXPECTED_SERVICE_VERSION} received={service}"
        )
