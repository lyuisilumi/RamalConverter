import io
import re

import chardet
import ftfy
import pandas as pd


MOJIBAKE_MARKERS_RE = re.compile(r'[ÃÂ][\u0080-\u00ff]|�')


def _looks_mojibake(value: str) -> bool:
    """Detecta mojibake comum, como 'AndrÃ©', 'SeguranÃ§a' e 'ExportaÃ§Ã£o'."""
    if not isinstance(value, str):
        return False
    return bool(MOJIBAKE_MARKERS_RE.search(value))


def _fix_mojibake(value: str) -> str:
    """Tenta reparar texto lido com o encoding errado."""
    if not isinstance(value, str):
        return value

    candidates = [value]

    try:
        candidates.append(ftfy.fix_text(value))
    except Exception:
        pass

    for source_encoding in ('cp1252', 'latin1'):
        try:
            candidates.append(value.encode(source_encoding).decode('utf-8'))
        except Exception:
            pass

    try:
        double_fixed = value.encode('cp1252').decode('utf-8')
        candidates.append(double_fixed.encode('cp1252').decode('utf-8'))
    except Exception:
        pass

    def score(text: str) -> int:
        mojibake_penalty = len(MOJIBAKE_MARKERS_RE.findall(text)) * 10
        replacement_penalty = text.count('�') * 20
        accented_bonus = len(re.findall(r'[À-ÖØ-öø-ÿ]', text))
        return accented_bonus - mojibake_penalty - replacement_penalty

    return max(candidates, key=score)


def _clean_text_value(value):
    if not isinstance(value, str):
        return value
    if _looks_mojibake(value):
        return _fix_mojibake(value)
    try:
        return ftfy.fix_text(value)
    except Exception:
        return value


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].apply(_clean_text_value)
    return df


class IOService:
    """Servico responsavel por leitura de arquivos de entrada."""

    def _read_csv_from_bytes(self, raw: bytes, encoding: str) -> pd.DataFrame:
        text = raw.decode(encoding)
        text = _fix_mojibake(text) if _looks_mojibake(text) else ftfy.fix_text(text)
        df = pd.read_csv(io.StringIO(text))
        return _clean_dataframe(df)

    def read_file(self, path: str, force_encoding: str = None) -> pd.DataFrame:
        path_low = path.lower()
        if path_low.endswith('.xlsx'):
            return _clean_dataframe(pd.read_excel(path, engine='openpyxl'))

        if path_low.endswith('.csv'):
            try:
                with open(path, 'rb') as f:
                    raw = f.read()

                if force_encoding and force_encoding.lower() != 'auto':
                    try:
                        return self._read_csv_from_bytes(raw, force_encoding)
                    except Exception as e:
                        raise IOError(f'Erro ao decodificar com encoding {force_encoding}: {e}')

                detected = chardet.detect(raw)
                detected_encoding = detected.get('encoding') or 'utf-8'
                encodings_to_try = [
                    detected_encoding,
                    'utf-8-sig',
                    'utf-8',
                    'cp1252',
                    'latin1',
                    'cp850',
                ]

                last_error = None
                for encoding in dict.fromkeys(encodings_to_try):
                    try:
                        return self._read_csv_from_bytes(raw, encoding)
                    except Exception as e:
                        last_error = e

                raise last_error
            except Exception as e:
                raise IOError(f'Erro ao ler CSV: {e}')

        raise ValueError('Formato de arquivo nao suportado. Use .xlsx ou .csv')
