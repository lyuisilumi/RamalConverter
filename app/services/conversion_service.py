import os
import pandas as pd
import unicodedata
from app.models.model import ConversionModel
from datetime import datetime


class ConversionService:
    """Aplica mapeamentos, prefixos/sufixos e gera CSV de saída."""

    DEST_FIELDS = [
        'Name','Number','First Name','Last Name','Phone Number','Mobile Number','E-mail Address',
        'Address','City','State','Postal Code','Comment','Id','Info','Presence','Directory','Starred'
    ]

    def convert_dataframe(self, df: pd.DataFrame, model: ConversionModel, outdir: str) -> str:
        # Cria DataFrame de saída com mesmas linhas
        out_df = pd.DataFrame(index=df.index)
        for f in self.DEST_FIELDS:
            out_df[f] = ""

        # Preencher a partir dos mapeamentos
        for dest, src in model.mappings.items():
            if src in df.columns:
                # converte para string preservando NaNs
                out_df[dest] = df[src].fillna("").astype(str)
                # normalizar unicode para evitar caracteres corrompidos
                out_df[dest] = out_df[dest].apply(lambda s: unicodedata.normalize('NFC', s) if isinstance(s, str) else s)

        # Aplicar prefixo/sufixo apenas para Name (conforme requisito)
        if model.prefix or model.suffix:
            def apply_ps(x):
                if x is None or x == "":
                    return x
                return f"{model.prefix}{x}{model.suffix}"
            out_df['Name'] = out_df['Name'].apply(apply_ps)

        # Aplicar valores fixos (sobrescreve)
        for k, v in model.fixed_values.items():
            if k in out_df.columns:
                out_df[k] = v

        # Garantir preservação da quantidade de linhas (já com índice de df)
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        fname = f"ramais_converted_{timestamp}.csv"
        outpath = os.path.join(outdir, fname)
        out_df.to_csv(outpath, index=False, encoding='utf-8-sig', sep=',')
        return outpath
