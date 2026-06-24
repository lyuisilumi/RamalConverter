import io
import pandas as pd
import chardet


class IOService:
    """Serviço responsável por leitura/escrita de arquivos de entrada/saída.

    Melhorias:
    - Ao ler CSV detecta encoding com chardet e decodifica o arquivo antes de passar para pandas.
    - Mantém leitura de .xlsx via openpyxl.
    """

    def read_file(self, path: str) -> pd.DataFrame:
        path_low = path.lower()
        if path_low.endswith('.xlsx'):
            return pd.read_excel(path, engine='openpyxl')
        if path_low.endswith('.csv'):
            try:
                with open(path, 'rb') as f:
                    raw = f.read()
                detected = chardet.detect(raw)
                enc = detected.get('encoding') or 'utf-8'
                # decodifica o conteúdo e passa como StringIO para pandas
                try:
                    text = raw.decode(enc)
                    return pd.read_csv(io.StringIO(text))
                except Exception:
                    for enc_try in ['cp1252', 'utf-8-sig', 'utf-8', 'cp850', 'latin1']:
                        try:
                            text = raw.decode(enc_try)
                            return pd.read_csv(io.StringIO(text))
                        except Exception:
                            continue
                    raise
            except Exception as e:
                raise IOError(f'Erro ao ler CSV: {e}')
        raise ValueError('Formato de arquivo não suportado. Use .xlsx ou .csv')
