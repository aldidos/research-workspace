from dataclasses import dataclass
import re
import yaml
import frontmatter

@dataclass(frozen=True)
class FrontmatterNormalizerConfig:
    """스키마에 덜 의존적인 프론트매터 정규화 설정."""

    block_scalar_fields: tuple[str, ...] = ("description",)
    block_style: str = "|-"
    indent: str = "  "
    strip_wrapper_quotes: bool = True
    quote_bare_wildcard: bool = True
    retry_on_scanner_error: bool = True


class FrontmatterNormalizer:
    """필드 화이트리스트 대신 YAML 문법 충돌 패턴 위주로 정규화하는 클래스."""

    _KEY_PATTERN = re.compile(r"^[A-Za-z0-9_-]+\s*:")
    _LINE_KEY_VALUE_PATTERN = re.compile(r"^([A-Za-z0-9_-]+)(\s*:\s*)(.*)$")
    _LIST_ITEM_WILDCARD_PATTERN = re.compile(r"^(\s*-\s*)\*(\s*)$")
    _BLOCK_SCALAR_TOKENS = frozenset({"|", ">", "|-", ">-", "|+", ">+"})
    _FRONTMATTER_PATTERN = re.compile(r"^---\s*\r?\n(.*?)\r?\n---\s*(.*)$", re.DOTALL)

    def __init__(self, config: FrontmatterNormalizerConfig | None = None) -> None:
        self.config = config or FrontmatterNormalizerConfig()

    def normalize(self, text: str) -> str:
        cleaned = self._strip_wrapper(text) if self.config.strip_wrapper_quotes else text.strip()
        parts = self._split_frontmatter(cleaned)
        if not parts:
            return cleaned

        header, body = parts
        rebuilt_header = self._rewrite_header(header.splitlines())
        if body:
            return f"---\n{rebuilt_header}\n---\n{body}"
        return f"---\n{rebuilt_header}\n---"

    def repair_line(self, text: str, line_index: int) -> str:
        """ScannerError가 발생한 0-based 라인을 보수적으로 감싸 재시도용 문자열을 만듭니다."""
        parts = self._split_frontmatter(text)
        if not parts:
            return text

        header, body = parts
        lines = header.splitlines()
        # '---' 헤더 라인을 제외한 헤더 내부 인덱스 계산
        header_idx = line_index - 1
        if not (0 <= header_idx < len(lines)):
            return text

        line = lines[header_idx]
        match = self._LINE_KEY_VALUE_PATTERN.match(line)
        if match:
            key, sep, value = match.group(1), match.group(2), match.group(3).strip()
            if value and value not in self._BLOCK_SCALAR_TOKENS:
                unwrapped = self._unwrap_outer_quotes(value)
                lines[header_idx] = f"{key}{sep}{self._to_block_scalar(unwrapped)}"

        rebuilt_header = "\n".join(lines)
        return f"---\n{rebuilt_header}\n---\n{body}" if body else f"---\n{rebuilt_header}\n---"

    def _strip_wrapper(self, text: str) -> str:
        cleaned = text.strip()
        for wrapper in ("'''", '"""', "''", '""'):
            if cleaned.startswith(wrapper) and cleaned.endswith(wrapper) and len(cleaned) > len(wrapper) * 2:
                return cleaned[len(wrapper):-len(wrapper)].strip()
        return cleaned

    def _split_frontmatter(self, text: str) -> tuple[str, str] | None:
        match = self._FRONTMATTER_PATTERN.match(text)
        if not match:
            return None
        return match.group(1), match.group(2)

    def _rewrite_header(self, lines: list[str]) -> str:
        block_fields = set(self.config.block_scalar_fields)
        rebuilt: list[str] = []
        idx = 0

        while idx < len(lines):
            line = lines[idx]
            sanitized = self._sanitize_bare_wildcard(line)

            key_match = self._LINE_KEY_VALUE_PATTERN.match(sanitized)
            if not key_match or key_match.group(1) not in block_fields:
                rebuilt.append(sanitized)
                idx += 1
                continue

            key = key_match.group(1)
            first_val = key_match.group(3).strip()
            if first_val in self._BLOCK_SCALAR_TOKENS:
                block, idx = self._consume_block_scalar(lines, idx)
                rebuilt.extend(self._sanitize_bare_wildcard(item) for item in block)
                continue

            content, idx = self._consume_field_lines(lines, idx, first_val)
            rebuilt.append(f"{key}: {self.config.block_style}")
            rebuilt.extend(self._to_block_scalar_lines(content))

        return "\n".join(rebuilt)

    def _sanitize_bare_wildcard(self, line: str) -> str:
        if not self.config.quote_bare_wildcard:
            return line

        list_match = self._LIST_ITEM_WILDCARD_PATTERN.match(line)
        if list_match:
            return f'{list_match.group(1)}"*"{list_match.group(2)}'

        kv_match = self._LINE_KEY_VALUE_PATTERN.match(line)
        if kv_match and kv_match.group(3).strip() == "*":
            return f'{kv_match.group(1)}{kv_match.group(2)}"*"'

        return line

    def _consume_block_scalar(self, lines: list[str], start: int) -> tuple[list[str], int]:
        end = start + 1
        while end < len(lines) and (lines[end].startswith(("  ", "\t")) or lines[end] == ""):
            end += 1
        return lines[start:end], end

    def _consume_field_lines(self, lines: list[str], start: int, first_val: str) -> tuple[str, int]:
        parts = [first_val] if first_val else []
        idx = start + 1
        while idx < len(lines) and not self._KEY_PATTERN.match(lines[idx]):
            parts.append(lines[idx])
            idx += 1
        return self._unwrap_outer_quotes("\n".join(parts).strip()), idx

    def _to_block_scalar(self, content: str) -> str:
        body = "\n".join(self._to_block_scalar_lines(content))
        return f"{self.config.block_style}\n{body}"

    def _to_block_scalar_lines(self, content: str) -> list[str]:
        target_lines = content.splitlines() or [""]
        return [f"{self.config.indent}{sub}" for sub in target_lines]

    @staticmethod
    def _unwrap_outer_quotes(value: str) -> str:
        if len(value) < 2 or value[0] != value[-1] or value[0] not in ('"', "'"):
            return value
        quote, inner = value[0], value[1:-1]
        return inner.replace('\\"', '"') if quote == '"' else inner.replace("''", "'")


class SubagentFrontmatterParser:
    """범용 정규화 + ScannerError 자동 복구를 지원하는 프론트매터 파서."""

    def __init__(
        self,
        normalizer: FrontmatterNormalizer | None = None,
        encoding: str = "utf-8",
    ) -> None:
        self.normalizer = normalizer or FrontmatterNormalizer()
        self.encoding = encoding

    def parse(self, text: str) -> dict[str, str]:
        normalized = self.normalizer.normalize(text)
        post = self._parse_with_retry(normalized)
        metadata = post[0] if isinstance(post, tuple) and post else {}
        if not isinstance(metadata, dict):
            return {"name": "", "description": ""}
        return {
            "name": str(metadata.get("name") or ""),
            "description": str(metadata.get("description") or ""),
        }

    def _parse_with_retry(self, normalized: str):
        try:
            return frontmatter.parse(normalized, self.encoding)
        except yaml.scanner.ScannerError as exc:
            config = self.normalizer.config
            mark = getattr(exc, "problem_mark", None)
            if not config.retry_on_scanner_error or mark is None:
                raise

            repaired = self.normalizer.repair_line(normalized, mark.line)
            if repaired == normalized:
                raise
            return frontmatter.parse(repaired, self.encoding)

if __name__ == '__main__' : 
    text = '''---
name: architect
description: Persistent agent that tracks how implementation evolves across task sets, answers questions, and updates upcoming tasks when things change. Does not write code. Persists across the feature.
tools: *
color: yellow
---
'''
    parser = SubagentFrontmatterParser()
    res = parser.parse(text)
    print(f'{res["name"]}:{res["description"]}')
