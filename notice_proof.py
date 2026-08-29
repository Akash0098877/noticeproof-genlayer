# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import typing
import hashlib


class NoticeProof(gl.Contract):
    """A public-source verifier for notices, circulars, and announcements."""

    last_claim: str
    last_source_url: str
    last_verdict: str
    trusted_domains: DynArray[str]
    notice_hashes: DynArray[str]
    notice_claims: DynArray[str]
    notice_sources: DynArray[str]
    notice_verdicts: DynArray[str]

    def __init__(self):
        self.last_claim = ""
        self.last_source_url = ""
        self.last_verdict = ""

    def _is_trusted_domain(self, source_url: str) -> bool:
        trusted = (
            "genlayer.com",
            "docs.genlayer.com",
            "github.com",
        )

        try:
            host = source_url.split("://", 1)[1].split("/", 1)[0].lower()
        except Exception:
            return False

        return any(
            host == domain or host.endswith("." + domain)
            for domain in trusted
        )

    @gl.public.write
    def verify(self, claim: str, source_url: str) -> typing.Any:
        """Verify a notice and preserve a historical record."""

        if len(claim.strip()) < 12:
            raise ValueError("[EXPECTED] Please provide a complete claim.")

        if not source_url.startswith("https://"):
            raise ValueError("[EXPECTED] Source URL must use HTTPS.")

        if not self._is_trusted_domain(source_url):
            raise ValueError("[EXPECTED] Source domain is not trusted.")

        def source_material() -> str:
            page = gl.nondet.web.get(source_url)
            return page.body.decode("utf-8")[:12000]

        verdict = gl.eq_principle.prompt_non_comparative(
            source_material,
            task=f"""
            Assess whether this public claim is supported by the supplied source.

            Claim: {claim}

            Return exactly two short paragraphs. The first must begin with one of
            SUPPORTED, MISLEADING, or INSUFFICIENT. The second must explain which
            details from the source support that assessment. Do not invent facts.
            """,
            criteria="""
            The answer begins with SUPPORTED, MISLEADING, or INSUFFICIENT.
            It directly assesses the supplied claim using only the retrieved source.
            It contains a concise, factual explanation and does not invent citations.
            """,
        )

        notice_hash = hashlib.sha256(
            (claim + "|" + source_url + "|" + verdict).encode("utf-8")
        ).hexdigest()

        self.notice_claims.append(claim)
        self.notice_sources.append(source_url)
        self.notice_verdicts.append(verdict)
        self.notice_hashes.append(notice_hash)

        self.last_claim = claim
        self.last_source_url = source_url
        self.last_verdict = verdict

        return verdict

    @gl.public.view
    def latest_result(self) -> str:
        return self.last_verdict

    @gl.public.view
    def latest_claim(self) -> str:
        return self.last_claim

    @gl.public.view
    def latest_source(self) -> str:
        return self.last_source_url

    @gl.public.view
    def history_length(self) -> int:
        return len(self.notice_hashes)

    @gl.public.view
    def get_history(self, index: int) -> typing.Any:
        if index < 0 or index >= len(self.notice_hashes):
            raise ValueError("[EXPECTED] History index out of range.")

        return {
            "claim": self.notice_claims[index],
            "source_url": self.notice_sources[index],
            "verdict": self.notice_verdicts[index],
            "content_hash": self.notice_hashes[index],
        }
