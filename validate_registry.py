"""Structural preflight only: relation claims must still be independently reviewed."""
import re

_ID = re.compile(r"[a-z][a-z0-9.-]*:[a-z0-9][a-z0-9._-]*")
KINDS = {"action", "fact", "guard", "scope", "consequence", "authority-role", "profile"}
SIGNATURES = {
    "has-scope-candidate": ("action", "scope"),
    "guard-for": ("guard", "action"),
    "state-fact-for": ("fact", "guard"),
    "consequence-candidate-for": ("consequence", "action"),
    "asserted-in-profile": ("action", "profile"),
    "reviewed-by": ("profile", "authority-role"),
}
def nonempty(s):
    return isinstance(s, str) and bool(s.strip())

def validate_registry(nodes: list, edges: list) -> None:
    ids = {}
    for node in nodes:
        if not isinstance(node, dict) or set(node) != {"id", "kind", "label"}:
            raise ValueError("invalid node fields")
        ident = node["id"]
        if not isinstance(ident, str) or not _ID.fullmatch(ident) or ident in ids:
            raise ValueError("invalid or duplicate identity")
        if not isinstance(node["kind"], str) or node["kind"] not in KINDS or not nonempty(node["label"]):
            raise ValueError("invalid node kind or label")
        ids[ident] = node["kind"]
    for edge in edges:
        if not isinstance(edge, dict) or set(edge) != {"from", "relation", "to", "witness"}:
            raise ValueError("invalid edge fields")
        if not all(nonempty(edge[k]) for k in edge):
            raise ValueError("invalid edge value")
        if edge["from"] not in ids or edge["to"] not in ids:
            raise ValueError("unknown endpoint")
        if SIGNATURES.get(edge["relation"]) != (ids[edge["from"]], ids[edge["to"]]):
            raise ValueError("unknown relation or mismatched endpoint kinds")
