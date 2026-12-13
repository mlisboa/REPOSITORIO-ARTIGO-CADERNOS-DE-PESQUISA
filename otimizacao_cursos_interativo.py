import pandas as pd
import subprocess
import os
import re

def ler_dados_excel(arquivo_excel):
    """Lê os dados da planilha Excel"""
    df = pd.read_excel(arquivo_excel)
    #df = pd.read_excel(arquivo_excel, sheet_name='DADOS')
    return df

def gerar_formulacao_matematica(df, dot, cenario):
    """Gera a formulação matemática no formato CPLEX LP"""
    
    # Organizar dados por grande área
    areas = df['GRANDE ÁREA'].unique()
    A = len(areas)  # Número de grandes áreas
    
    # Criar mapeamento de áreas para índices
    area_to_index = {area: i+1 for i, area in enumerate(areas)}
    
    # Criar estrutura de dados
    dados_por_area = {}
    for area in areas:
        cursos_area = df[df['GRANDE ÁREA'] == area]
        dados_por_area[area] = {
            'cursos': cursos_area['CURSO'].tolist(),
            'custos': cursos_area['CUSTO PREVISTO'].tolist(),
            'servidores': cursos_area['No DE SERVIDORES PREVISTOS'].tolist(),
            'obrigatorio': cursos_area['OBRIGATÓRIO'].tolist(),
            'peso': cursos_area['PESO'].iloc[0]  # Peso é o mesmo para toda a área
        }
    
    # Iniciar formulação
    formulacao = []
    
    # Função objetivo: MAXIMIZE EFICIENCIA
    #formulacao.append("MAXIMIZE")
    obj_terms = []
    
    for area in areas:
        i = area_to_index[area]
        peso = dados_por_area[area]['peso']
        custo = dados_por_area[area]['custos']
        for j, (curso, servidores, custo) in enumerate(zip(dados_por_area[area]['cursos'], 
                                                   dados_por_area[area]['servidores'],
                                                   dados_por_area[area]['custos']), 1):
            
            if cenario==1 : #estado de normalidade
                coef = servidores
                obj_terms.append(f"{coef} X{i}_{j}")
            if cenario==2 : #Estado de Contingenciamento (austeridade fiscal)
                custo = 1000000 - custo # quanto menor o custo melhor
                coef = (custo * servidores)
                obj_terms.append(f"{coef} X{i}_{j}")
            if cenario==3 : #Estado de Fortalecimento (emenda à ação 4572)
                custo = 1000000 - custo # quanto menor o custo melhor
                coef = (custo * servidores) * peso
                obj_terms.append(f"{coef} X{i}_{j}")
                
    
    formulacao.append("MAXIMIZE EFICIENCIA: " + " + ".join(obj_terms))
    formulacao.append("")
    
    # Restrições
    formulacao.append("SUBJECT TO")
    
    # Restrição orçamentária: soma dos custos <= DOT
    orcamento_terms = []
    for area in areas:
        i = area_to_index[area]
        for j, custo in enumerate(dados_por_area[area]['custos'], 1):
            orcamento_terms.append(f"{custo} X{i}_{j}")
    
    formulacao.append(f"ORCAMENTO: {' + '.join(orcamento_terms)} <= {dot}")
    
    # Definição de NTS (Número Total de Servidores)
    nts_terms = []
    for area in areas:
        i = area_to_index[area]
        for j, servidores in enumerate(dados_por_area[area]['servidores'], 1):
            nts_terms.append(f"{servidores} X{i}_{j}")
    
    formulacao.append(f"NTS_DEF: NTS - {' - '.join(nts_terms)} = 0")
    
    # Definição de CE (Custo Total)
    ce_terms = []
    for area in areas:
        i = area_to_index[area]
        for j, custo in enumerate(dados_por_area[area]['custos'], 1):
            ce_terms.append(f"{custo} X{i}_{j}")
    
    formulacao.append(f"CE_DEF: CE - {' - '.join(ce_terms)} = 0")
    
    # Restrições obrigatórias (apenas para Xij = 1)
    for area in areas:
        i = area_to_index[area]
        for j, obrigatorio in enumerate(dados_por_area[area]['obrigatorio'], 1):
            var_name = f"X{i}_{j}"
            if obrigatorio == 1:
                formulacao.append(f"OBRIG_{var_name}: {var_name} = 1")
    
    formulacao.append("")
    
    # Variáveis binárias
    formulacao.append("BINARY")
    vars_binarias = []
    for area in areas:
        i = area_to_index[area]
        for j in range(1, len(dados_por_area[area]['cursos']) + 1):
            vars_binarias.append(f"X{i}_{j}")
    
    formulacao.append(" ".join(vars_binarias))
    formulacao.append("")
    
    formulacao.append("END")
    
    return "\n".join(formulacao), dados_por_area, area_to_index

def executar_glpsol(arquivo_lp, arquivo_resultado):
    """Executa o GLPSOL para resolver o problema"""
    try:
        cmd = f"glpsol --lp {arquivo_lp} -o {arquivo_resultado}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def processar_resultado(arquivo_resultado, dados_por_area, area_to_index, df):
    """Processa o arquivo de resultado do GLPSOL"""
    try:
        with open(arquivo_resultado, 'r') as f:
            conteudo = f.read()
        
        # Extrair valores das variáveis
        variaveis_secao = False
        variaveis = {}
        
        linhas = conteudo.split('\n')
        for linha in linhas:
            if 'Column name' in linha and 'Activity' in linha:
                variaveis_secao = True
                continue
            
            if variaveis_secao and linha.strip():
                if linha.startswith('Integer feasibility'):
                    break
                
                # Parse da linha de variável
                parts = linha.split()
                if len(parts) >= 4 and not linha.startswith('------'):
                    var_name = parts[1]
                    activity = parts[3]
                    try:
                        variaveis[var_name] = float(activity)
                    except ValueError:
                        continue
        
        # Calcular NTS
        nts = 0
        cursos_selecionados = []
        valor_estimado = 0
        
        # Mapear variáveis X para cursos
        for area in dados_por_area:
            i = area_to_index[area]
            for j, curso in enumerate(dados_por_area[area]['cursos'], 1):
                var_name = f"X{i}_{j}"
                if var_name in variaveis and variaveis[var_name] == 1.0:
                    cursos_selecionados.append(curso)
                    nts += dados_por_area[area]['servidores'][j-1]
                    valor_estimado += dados_por_area[area]['custos'][j-1]
        
        # Se NTS não foi calculado corretamente, pegar do resultado
        if 'NTS' in variaveis:
            nts_resultado = int(variaveis['NTS'])
        else:
            nts_resultado = nts
        
        # Se CE não foi calculado corretamente, pegar do resultado  
        if 'CE' in variaveis:
            valor_resultado = int(variaveis['CE'])
        else:
            valor_resultado = valor_estimado
        
        # Usar os valores calculados manualmente se os do resultado forem 0
        if nts_resultado == 0 and nts > 0:
            nts_final = nts
        else:
            nts_final = nts_resultado
            
        if valor_resultado == 0 and valor_estimado > 0:
            valor_final = valor_estimado
        else:
            valor_final = valor_resultado
        
        return nts_final, cursos_selecionados, valor_final, variaveis
        
    except Exception as e:
        print(f"Erro ao processar resultado: {e}")
        return 0, [], 0, {}

def main():
    # Ler DOT do usuário
    print("=== SISTEMA DE OTIMIZAÇÃO DE CURSOS/AÇÕES ===")
    print()
    arquivo_excel = input("Digite o nome do arquivo com os dados: ")
    print()
    print("\nTipos de Cenário\n1-Normalidade\n2-Contigenciamento\n3-Fortalecimento\n")
    cenario=int(input("Digite a opção de cenário: "))
        
    
    # Ler dados da planilha
    #arquivo_excel = 'PlanilhaPDP2020-2024_comfiltroTD.xlsx'
    #arquivo_excel = 'Base para modelo matematico_v2.xlsx'
    if arquivo_excel=="":
        arquivo_excel = 'Tabela_Exemplo.xlsx' 
    
    print("arquivo_excel =",arquivo_excel) 
    
    print("Lendo dados da planilha...")
    df = ler_dados_excel(arquivo_excel)
    
    # Criar a coluna PESO de acordo com o cenário
    if cenario in (1, 2):
        df['PESO'] = 1

    elif cenario == 3:
        df['PESO'] = df['GRANDE ÁREA'].apply(
            lambda x: 1 if str(x).strip().upper() == "INOVAÇÃO" else 2
        )
    
    print(df)
    
    print(df.columns)
    
    input("Digite <ENTER> para Continuar")
    
    dot = df['DOTAÇÃO ORÇAMENTÁRIA ATUAL'].unique()
    print("dot=",dot)
    dot=dot[0]
    
    print(f"Dotação Orçamentária Total (DOT) = {dot}")
    print(type(dot))
    
    if dot <= 0:
    
        # Ler DOT do usuário pelo teclado
        while True:
            try:
                dot = float(input("Digite a Dotação Orçamentária Total (DOT): "))
                if dot > 0:
                    break
                else:
                    print("Por favor, digite um valor positivo.")
            except ValueError:
                print("Por favor, digite um número válido.")
    
    print(f"Dotação Orçamentária Total (DOT) = {dot}")
    print()
    
    print(f"Dados carregados: {len(df)} cursos/ações em {len(df['GRANDE ÁREA'].unique())} grandes áreas")
    print("Grandes áreas:", df['GRANDE ÁREA'].unique().tolist())
    print()
    
    # Gerar formulação matemática
    print("Gerando formulação matemática...")
    formulacao, dados_por_area, area_to_index = gerar_formulacao_matematica(df, dot, cenario)
    
    # Salvar formulação
    arquivo_lp = 'formulacao_matematica.lp'
    with open(arquivo_lp, 'w') as f:
        f.write(formulacao)
    
    print(f"Formulação matemática salva em: {arquivo_lp}")
    print()
    
    # Executar GLPSOL
    print("Executando GLPSOL...")
    arquivo_resultado = 'resultado_formulacao.txt'
    sucesso, stdout, stderr = executar_glpsol(arquivo_lp, arquivo_resultado)
    
    if not sucesso:
        print("Erro ao executar GLPSOL:")
        print("STDOUT:", stdout)
        print("STDERR:", stderr)
        return
    
    print("GLPSOL executado com sucesso!")
    print()
    
    # Processar resultados
    print("Processando resultados...")
    nts, cursos_selecionados, valor_estimado, variaveis = processar_resultado(
        arquivo_resultado, dados_por_area, area_to_index, df)
    
    # Apresentar resultados
    print("=== RESULTADOS ===")
    print()
    print(f"NTS (Número Total de Servidores a Serem Atendidos): {nts}")
    print()
    print("Cursos/Ações Selecionados (Xij = 1):")
    for i, curso in enumerate(cursos_selecionados, 1):
        print(f"  {i}. {curso}")
    print()
    print(f"Valor Estimado dos Cursos/Ações: {valor_estimado}")
    print()
    
    # Mostrar detalhes das variáveis
    print("=== DETALHES DAS VARIÁVEIS ===")
    for var_name, value in variaveis.items():
        if var_name.startswith('X') and value == 1.0:
            print(f"{var_name} = {value}")

if __name__ == "__main__":
    main()

