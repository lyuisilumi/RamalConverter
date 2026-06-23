# RamalConverter

Aplicação desktop em Python (Tkinter) para conversão e formatação de planilhas de ramais.

Funcionalidades principais:
- Importar arquivos `.xlsx` e `.csv`
- Visualizar prévia das primeiras linhas
- Mapear colunas de origem para campos de destino via UI (ComboBoxes)
- Aplicar prefixo, sufixo e valores fixos
- Salvar e carregar modelos de mapeamento em JSON
- Exportar CSV formatado (UTF-8, vírgula)

Estrutura do projeto:

app/
├── main.py
├── ui/
├── services/
├── models/
├── utils/
├── templates/
└── config/

Requisitos:
- Python 3.8+
- Dependências em `requirements.txt` (instalar com `pip install -r requirements.txt`).
- `tkinter` faz parte da biblioteca padrão (em algumas distribuições Linux pode ser necessário instalar pacote adicional).

Como executar:

```bash
python -m app.main
```

Salvar/Carregar modelos:
- Use os botões "Salvar Modelo" e "Carregar Modelo" para persistir configurações em JSON.

Geração do executável (PyInstaller):

- Exemplo simples para gerar executável (Windows):

```bash
pip install pyinstaller
pyinstaller --onefile --windowed -n RamalConverter -p . app/main.py
```

Observações:
- O projeto está preparado para uso e futuras melhorias.
- Teste com arquivos pequenos antes de processar grandes planilhas.

