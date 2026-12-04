import datetime
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID


def create_opcua_cert(
    cert_path: Path,
    key_path: Path,
    common_name: str,
    app_uri: str,
    eku_oid: x509.ObjectIdentifier,
) -> None:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "HVDC Lab"),
    ])

    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=365))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=True,
                key_encipherment=True,
                data_encipherment=True,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(x509.ExtendedKeyUsage([eku_oid]), critical=False)
        .add_extension(
            x509.SubjectAlternativeName([
                x509.UniformResourceIdentifier(app_uri),
                x509.DNSName("localhost"),
            ]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )

    key_path.write_bytes(
        key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.DER))


def main() -> None:
    cert_dir = Path("opcua/certs")
    cert_dir.mkdir(parents=True, exist_ok=True)

    create_opcua_cert(
        cert_path=cert_dir / "server_cert.der",
        key_path=cert_dir / "server_key.pem",
        common_name="HVDC AAS OPC UA Server",
        app_uri="urn:hvdc:aas:lab:server",
        eku_oid=ExtendedKeyUsageOID.SERVER_AUTH,
    )
    create_opcua_cert(
        cert_path=cert_dir / "client_cert.der",
        key_path=cert_dir / "client_key.pem",
        common_name="HVDC AAS OPC UA Client",
        app_uri="urn:hvdc:aas:lab:client",
        eku_oid=ExtendedKeyUsageOID.CLIENT_AUTH,
    )
    print("Generated server_cert.der, server_key.pem, client_cert.der, client_key.pem in opcua/certs/")


if __name__ == "__main__":
    main()

