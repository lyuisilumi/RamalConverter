# RamalConverter

O **RamalConverter** é uma aplicação desktop desenvolvida em Python projetada para otimizar e padronizar o gerenciamento de ramais telefônicos corporativos. 

O sistema resolve um problema prático recorrente de infraestrutura de TI: ele serve como ponte inteligente de dados, recebendo relatórios de ramais gerados e exportados diretamente pelo PABX **Issabel** (Asterisk) e convertendo-os para os padrões de importação do softphone **MicroSIP** ou para a base cadastral de contatos da **IntraNet** da empresa.

---

## 🏢 Cenário e Utilidade Corporativa

Nas operações do dia a dia da empresa, o PABX centraliza a telefonia de todos os colaboradores, gerando arquivos de ramais brutos em formato `.csv` (como o padrão `extensions.csv`). 

Contudo, esses dados brutos possuem estruturas complexas de rede (como senhas, contextos SIP e prioridades de gravação) que não podem ser lidos diretamente por ferramentas de usuários ou de páginas Web de catálogo de contatos.

O **RamalConverter** automatiza esse fluxo operacional em dois modos selecionáveis:

* **Modo MicroSIP:** Filtra e reorganiza os dados para o layout de 17 colunas de catálogo de contatos aceito nativamente pela importação do softphone **MicroSIP**, limpando caracteres e mojibakes de codificação automaticamente.
* **Modo IntraNet:** Gera uma planilha simplificada com foco estrito em 4 colunas (`Numero`, `Nome`, `Setor`, `Unidade`). Este modo conta com inteligência para quebrar campos compostos do PABX (ex: *"Acerto de Gado - Renato"*) separando o setor do nome da pessoa, e replicar de forma inteligente strings de parte única (ex: *"Segurança do Trabalho"* ou *"Daniela"*) em ambas as colunas de dados, prevenindo lacunas no catálogo corporativo.

---

## ⚡ Principais Recursos

- **Suporte Multiformato:** Importação e processamento direto de arquivos `.xlsx` e `.csv`.
- **Limpeza Automática de Codificação:** Detecção automática de encondings e reparo de caracteres especiais corrompidos (*mojibakes*) comuns em relatórios legados.
- **Visualização Prévia:** Painel integrado para visualização instantânea de prévia das primeiras 200 linhas de dados.
- **Dois Modos de Conversão:**
  * **MicroSIP** (Exportação com cabeçalho completo de 17 colunas).
  * **IntraNet** (Filtro e transformação dinâmica de 4 colunas com divisão inteligente).
- **Exportação para PDF Formatada:** Gera listas de ramais em formato de documento PDF (A4) prontas para impressão ou visualização rápida, com cabeçalhos decorados e numeração de páginas inteligente.
- **Opções de Ordenação Flexíveis:** Permite ordenar a lista final por setor (com agrupamento visual inteligente) ou de forma totalmente alfabética.
- **Mapeamento de Campos Adaptativo:** Associa colunas de entrada a destinos específicos de maneira visual, incluindo inserção de valores fixos, prefixos e sufixos.
- **Modelos de Mapeamento Salváveis:** Permite exportar e importar configurações de mapeamento em formato JSON para automatizar conversões futuras sem a necessidade de reconfiguração manual.

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3.8+
- **Interface Gráfica (GUI):** CustomTkinter (Visual Premium com suporte a temas Dark/Light nativos do sistema).
- **Processamento de Dados:** Pandas & OpenPyXL.
- **Limpeza de Strings:** FTFY (*Fixes Text For You*) e Chardet para tratamento inteligente de Mojibakes.

---

## 📦 Instalação e Configuração

### 1. Pré-requisitos
Certifique-se de possuir o Python instalado em sua máquina.

### 2. Instalar Dependências
Clone o repositório e instale as bibliotecas requeridas executando:
```bash
pip install -r requirements.txt
```

### 3. Como Executar
Inicie o aplicativo a partir do diretório raiz:
```bash
python -m app.main
```

---

## 🚀 Como Utilizar o Sistema

1. **Importação:** Clique em **"Selecionar Arquivo"** e carregue o arquivo extraído do Issabel PABX (`.csv` ou `.xlsx`).
2. **Prévia:** Clique em **"Visualizar Dados"** para carregar a planilha na tabela de exibição da UI.
3. **Modo:** Escolha o modo de conversão no menu suspenso superior:
   * Escolha **MicroSIP** se for gerar o catálogo de contatos para o softphone.
   * Escolha **IntraNet** se for gerar a base simplificada para o catálogo de contatos da intranet da empresa.
4. **Mapeamento:** No painel inferior de mapeamentos, selecione qual coluna de origem corresponde a cada campo requerido.
   * *Dica:* Se você utiliza um mapeamento recorrente, salve-o clicando em **"Salvar Modelo"** (salva em JSON). Nas próximas execuções, basta clicar em **"Carregar Modelo"** para preencher a UI instantaneamente.
5. **Processamento:** Clique em **"Converter"**, escolha a pasta de destino e salve o arquivo final. O sistema gerará o arquivo pronto e com o caractere BOM (`utf-8-sig`) ativo para abertura direta no Microsoft Excel sem erros de formatação nos acentos.
6. **Exportação em PDF (Opcional):** Para gerar uma folha impressa ou documento de distribuição rápida, clique em **"Exportar PDF"**. Na janela que surgir, selecione a ordenação preferida (**Por Setor** ou **Ordem Alfabética**) e selecione o local para gravação do arquivo `.pdf`.

---

## 📂 Estrutura do Projeto

```text
RamalConverter/
├── app/
│   ├── main.py              # Ponto de entrada da aplicação
│   ├── models/
│   │   └── model.py         # Estrutura do modelo de conversão
│   ├── services/
│   │   ├── io_service.py    # Leitura e detecção de mojibakes
│   │   ├── model_service.py # Carga/Gravação de arquivos JSON de modelo
│   │   ├── conversion_service.py # Mecanismo de transformação de dados
│   │   └── pdf_service.py   # Serviço de geração e paginação de relatórios PDF
│   ├── ui/
│   │   ├── main_window.py   # Lógica e layout do CustomTkinter
│   │   ├── pdf_export_dialog.py # Interface para seleção de ordenação de PDF
│   │   └── logo.ico         # Logotipo da janela e ícone do executável
│   └── utils/
│       └── helpers.py       # Funções utilitárias
├── requirements.txt         # Pacotes de dependências
└── README.md                # Documentação oficial
```

---

## 🖥️ Compilação para Executável (Windows)

Você pode compilar o aplicativo para um executável único (`.exe`) independente de terminal usando o **PyInstaller**.

1. Instale o PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Execute o comando de compilação a partir da raiz do projeto:
   ```bash
   pyinstaller --onefile --windowed --add-data "app/ui/logo.ico;app/ui" --icon=app/ui/logo.ico -n RamalConverter app/main.py
   ```
O executável compilado e empacotado estará disponível na pasta `/dist/RamalConverter.exe` pronta para uso em qualquer máquina Windows.
