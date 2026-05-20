from __future__ import annotations

import re


SECTION_ORDER = (
    "qp",
    "hda",
    "resultados_exames",
    "medicacoes_uso",
    "ef",
    "hd",
    "conduta",
    "cid",
    "observacoes",
)

SECTION_TITLES = {
    "qp": "QP",
    "hda": "HDA",
    "resultados_exames": "Resultados de exames",
    "medicacoes_uso": "Medicações em uso",
    "ef": "EF",
    "hd": "HD",
    "conduta": "Conduta",
    "cid": "CID principal",
    "observacoes": "Observações",
}

OPTIONAL_SECTIONS = {"resultados_exames", "medicacoes_uso", "cid", "observacoes"}

_ALIASES = {
    "qp": "qp",
    "queixa principal": "qp",
    "hda": "hda",
    "hma": "hda",
    "historia da doenca atual": "hda",
    "história da doença atual": "hda",
    "historia moléstia atual": "hda",
    "historia da molestia atual": "hda",
    "história da moléstia atual": "hda",
    "resultados de exames": "resultados_exames",
    "resultado de exames": "resultados_exames",
    "exames": "resultados_exames",
    "exames complementares": "resultados_exames",
    "medicacoes em uso": "medicacoes_uso",
    "medicações em uso": "medicacoes_uso",
    "medicamentos em uso": "medicacoes_uso",
    "medicacao em uso": "medicacoes_uso",
    "medicação em uso": "medicacoes_uso",
    "ef": "ef",
    "exame fisico": "ef",
    "exame físico": "ef",
    "hd": "hd",
    "hipotese diagnostica": "hd",
    "hipótese diagnóstica": "hd",
    "conduta": "conduta",
    "cid": "cid",
    "cid principal": "cid",
}

_HEADING_RE = re.compile(r"^\s*([^:\n]{1,80})\s*:\s*(.*)$")


def empty_evolution_sections() -> dict[str, str]:
    return {key: "" for key in SECTION_ORDER}


def parse_evolution_text(text: str) -> dict[str, str]:
    sections = empty_evolution_sections()
    current_key: str | None = None
    leftovers: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        match = _HEADING_RE.match(line)

        if match:
            title = _normalize_heading(match.group(1))
            key = _ALIASES.get(title)
            if key:
                current_key = key
                first_content = match.group(2).strip()
                if first_content:
                    _append_line(sections, current_key, first_content)
                continue
            current_key = "observacoes"
            _append_line(sections, current_key, line)
            continue

        if current_key:
            _append_line(sections, current_key, line)
        elif line.strip():
            leftovers.append(line)

    if leftovers:
        _append_line(sections, "observacoes", "\n".join(leftovers))

    return {key: value.strip() for key, value in sections.items()}


def format_section(key: str, content: str) -> str:
    title = SECTION_TITLES.get(key, key)
    clean_content = content.strip()
    if not clean_content:
        return ""
    return f"{title}:\n{clean_content}"


def format_full_evolution(sections: dict[str, str]) -> str:
    parts = [
        format_section(key, sections.get(key, ""))
        for key in SECTION_ORDER
        if sections.get(key, "").strip()
    ]
    return "\n\n".join(part for part in parts if part)


def _append_line(sections: dict[str, str], key: str, line: str) -> None:
    if sections[key]:
        sections[key] += "\n" + line
    else:
        sections[key] = line


def _normalize_heading(title: str) -> str:
    normalized = " ".join(title.strip().lower().split())
    return normalized
