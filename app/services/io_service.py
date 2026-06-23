import pandas as pd


class IOService:
    """Serviço responsável por leitura/escrita de arquivos de entrada/saída."""

    def read_file(self, path: str) -> pd.DataFrame:
        path_low = path.lower()
        if path_low.endswith('.xlsx'):
            return pd.read_excel(path, engine='openpyxl')
        if path_low.endswith('.csv'):
            # tenta detectar encoding UTF-8 e leia
            return pd.read_csv(path, encoding='utf-8')
        raise ValueError('Formato de arquivo não suportado. Use .xlsx ou .csv')
