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

    def convert_dataframe(self, df: pd.DataFrame, model: ConversionModel, outdir: str, mode: str = "custom") -> str:
        if mode == "simplified":
            out_df = pd.DataFrame(index=df.index)
        
            src_num = model.mappings.get('Numero')
            if src_num and src_num in df.columns:
                out_df['Numero'] = df[src_num].fillna("").astype(str).apply(lambda x: x[:-2] if x.endswith('.0') else x)
            else:
                out_df['Numero'] = ""
            
            src_name = model.mappings.get('Nome/Descricao')
            names = []
            sectors = []
            if src_name and src_name in df.columns:
                for _, val in df[src_name].fillna("").astype(str).items():
                    val = val.strip()
                    parts = [p.strip() for p in val.split('-')]
                    if len(parts) == 2:
                        sectors.append(parts[0])
                        names.append(parts[1])
                    else:
                        #Replicação do mesmo valor se for de parte única 
                        sectors.append(val)
                        names.append(val)
            else:
                names = [""] * len(df)
                sectors = [""] * len(df)
                
            out_df['Nome'] = names
            out_df['Setor'] = sectors
            
            # Normalizar unicode
            out_df['Nome'] = out_df['Nome'].apply(lambda s: unicodedata.normalize('NFC', s) if isinstance(s, str) else s)
            out_df['Setor'] = out_df['Setor'].apply(lambda s: unicodedata.normalize('NFC', s) if isinstance(s, str) else s)
            
            out_df['Unidade'] = model.fixed_values.get('Unidade', 'Pirapozinho')
            out_df['Unidade'] = out_df['Unidade'].apply(lambda u: u.strip() if isinstance(u, str) and u.strip() else 'Pirapozinho')
                
            out_df = out_df[['Numero', 'Nome', 'Setor', 'Unidade']]
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            fname = f"ramais_converted_{timestamp}.csv"
            outpath = os.path.join(outdir, fname)
            out_df.to_csv(outpath, index=False, encoding='utf-8-sig', sep=',')
            return outpath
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
