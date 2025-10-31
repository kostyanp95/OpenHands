from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class ProviderHostInfo:
    """Normalized host information for a git provider."""

    base_url: str
    domain: str
    scheme: str
    verify_ssl: bool
    is_custom: bool


def normalize_provider_host(
    host: str | None,
    default_domain: str,
    *,
    default_scheme: str = 'https',
    disable_ssl_for_custom: bool = False,
) -> ProviderHostInfo:
    """Normalize a provider host string into structured components.

    Args:
        host: Raw host input which may include a scheme or be empty.
        default_domain: The default domain for the provider (without scheme).
        default_scheme: Scheme to assume when none is provided.
        disable_ssl_for_custom: Whether to disable TLS verification for
            non-default domains when using HTTPS. (Useful for self-hosted
            instances with self-signed certificates.)

    Returns:
        ProviderHostInfo containing normalized host metadata.
    """

    raw_host = (host or '').strip()
    if not raw_host:
        base_url = f'{default_scheme}://{default_domain}'
        return ProviderHostInfo(
            base_url=base_url,
            domain=default_domain,
            scheme=default_scheme,
            verify_ssl=True,
            is_custom=False,
        )

    trimmed_host = raw_host.rstrip('/')
    host_with_scheme = (
        trimmed_host
        if '://' in trimmed_host
        else f'{default_scheme}://{trimmed_host}'
    )

    parsed = urlparse(host_with_scheme)
    scheme = parsed.scheme or default_scheme
    domain = parsed.netloc or parsed.path
    base_url = f'{scheme}://{domain}'

    is_custom = domain.lower() != default_domain.lower()

    verify_ssl = True
    if scheme == 'http':
        verify_ssl = False
    elif disable_ssl_for_custom and is_custom:
        verify_ssl = False

    return ProviderHostInfo(
        base_url=base_url,
        domain=domain,
        scheme=scheme,
        verify_ssl=verify_ssl,
        is_custom=is_custom,
    )
