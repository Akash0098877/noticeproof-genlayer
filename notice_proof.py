# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import typing


class NoticeProof(gl.Contract):
    """A public-source verifier for notices, circulars, and announcements."""

    last_claim: str
    last_source_url: str
    last_verdict: str

    def __init__(self):
        self.last_claim = ""
        self.last_source_url = ""
        self.last_verdict = ""

    @gl.public.write
    def verify(self, claim: str, source_url: str) -> typing.Any:
        """Fetch an official source and store a consensus-accepted verdict."""
        if len(claim.strip()) < 12:
            raise ValueError("[EXPECTED] Please provide a complete claim.")
        if not source_url.startswith("https://"):
            raise ValueError("[EXPECTED] Source URL must use HTTPS.")

        def source_material() -> str:
            # GenLayer validators independently retrieve the public source.
            page = gl.nondet.web.get(source_url)
            return page.body.decode("utf-8")[:12000]

        self.last_verdict = gl.eq_principle.prompt_non_comparative(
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
        self.last_claim = claim
        self.last_source_url = source_url

    @gl.public.view
    def latest_result(self) -> str:
        return self.last_verdict

    @gl.public.view
    def latest_claim(self) -> str:
        return self.last_claim

    @gl.public.view
    def latest_source(self) -> str:
        return self.last_source_url
