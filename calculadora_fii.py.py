# =================================================================
# WEB APP: CALCULADORA DE FIIS COM STREAMLIT - VERSÃO COMPLETA
# =================================================================
import streamlit as st
import math

# Configurações iniciais da página
st.set_page_config(
    page_title="Calculadora de FIIs",
    layout="centered",
    initial_sidebar_state="expanded",
)

# Funções de formatação para garantir o padrão PT-BR (vírgula decimal, ponto milhar)
def formatar_pt_br(valor):
    """Formata um float ou int para string no padrão brasileiro."""
    if isinstance(valor, (int, float)):
        # Usa o método string format com separadores, depois substitui
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(valor)

# Título do aplicativo
st.title("💰 Calculadora de Renda Passiva em FIIs")
st.markdown("Use esta ferramenta para simular seu lucro, calcular o investimento necessário, ou **simular o tempo até sua meta!**")
st.divider()


# --- Seleção do Modo de Cálculo na Sidebar ---

modo_calculo = st.sidebar.selectbox(
    "Escolha o que você deseja calcular:",
    ("1. Simular Lucro Mensal", 
     "2. Calcular Investimento Necessário", 
     "3. Simular Tempo para a Meta")
)

# --- Entrada de dados comuns (na Sidebar) ---

st.sidebar.header("Dados do FII")
ticker = st.sidebar.text_input("Ticker do FII (ex: MXRF11):", value="MXRF11").upper()
st.sidebar.caption("Use o ponto para decimais (ex: 9.50)")

rendimento_por_cota = st.sidebar.number_input(
    f"Último rendimento (dividendo) por cota: R$", 
    min_value=0.00, 
    value=0.10, 
    step=0.01
)
preco_cota_atual = st.sidebar.number_input(
    f"Preço atual de mercado da cota: R$", 
    min_value=0.01, 
    value=9.50, 
    step=0.01
)

# --- Funções de Cálculo ---

def exibir_resultados(titulo, investimento_total, renda_mensal, cotas=None):
    """Função centralizada para exibir os resultados."""
    
    st.header(titulo)
    
    # Cálculos de DY
    if preco_cota_atual > 0:
        dy_mensal = (rendimento_por_cota / preco_cota_atual) * 100
        dy_anual_aproximado = dy_mensal * 12
    else:
        dy_mensal = 0.00
        dy_anual_aproximado = 0.00

    col1, col2, col3, col4 = st.columns(4)
    
    # Usando a função de formatação para os valores R$
    with col1:
        st.metric("Total Investido (Aprox.)", f"R$ {formatar_pt_br(investimento_total)}")
    with col2:
        st.metric("Renda Passiva Mensal", f"R$ {formatar_pt_br(renda_mensal)}")
    with col3:
        st.metric("DY Mensal", f"{dy_mensal:.2f}%")
    with col4:
        st.metric("DY Anualizado (Aprox.)", f"{dy_anual_aproximado:.2f}%")

    if cotas is not None:
        st.markdown(f"**📈 Número de Cotas Necessárias:** **{cotas:,.0f} cotas**".replace(",", "."))


def simular_lucro(ticker, rendimento_por_cota, preco_cota_atual):
    """Interface para o cálculo do lucro, dado o investimento."""
    
    st.subheader(f"Simulação de Lucro para {ticker}")

    num_cotas = st.number_input(
        "Quantas cotas você possui/planeja comprar?", 
        min_value=1, 
        value=736, 
        step=1
    )
    
    if st.button("Calcular Lucro Mensal"):
        renda_mensal = num_cotas * rendimento_por_cota
        investimento_total = num_cotas * preco_cota_atual
        
        exibir_resultados(
            f"Resultados para {num_cotas} Cotas de {ticker}",
            investimento_total,
            renda_mensal,
            cotas=None
        )


def calcular_investimento(ticker, rendimento_por_cota, preco_cota_atual):
    """Interface para o cálculo do investimento necessário, dado o lucro desejado."""
    
    st.subheader(f"Cálculo de Investimento para a Meta de {ticker}")

    renda_desejada = st.number_input(
        "Qual a renda MENSAL (lucro) que você deseja alcançar? R$", 
        min_value=1.00, 
        value=1500.00, 
        step=50.00
    )
    
    if st.button("Calcular Investimento Total"):
        if rendimento_por_cota <= 0:
            st.error("O rendimento por cota deve ser maior que zero para calcular.")
            return

        num_cotas_necessarias_float = renda_desejada / rendimento_por_cota
        num_cotas_necessarias = math.ceil(num_cotas_necessarias_float)
        investimento_total = num_cotas_necessarias * preco_cota_atual
        
        exibir_resultados(
            f"Investimento Necessário para R$ {formatar_pt_br(renda_desejada)}/mês",
            investimento_total,
            renda_desejada,
            cotas=num_cotas_necessarias
        )


def calcular_tempo_para_meta(ticker, rendimento_por_cota, preco_cota_atual):
    """Calcula o tempo necessário para atingir a renda mensal desejada com aportes e reinvestimento."""

    st.subheader(f"Simulação de Tempo para a Meta com {ticker}")
    
    # Entradas Específicas
    col_a, col_b = st.columns(2)
    with col_a:
        aporte_inicial = st.number_input(
            "Aporte Inicial (seu capital atual): R$", 
            min_value=0.00, 
            value=7000.00, 
            step=100.00
        )
    with col_b:
        aporte_mensal = st.number_input(
            "Aporte Mensal (Seu investimento constante): R$", 
            min_value=0.00, 
            value=500.00, 
            step=50.00
        )
        
    renda_alvo = st.number_input(
        "Meta de Renda Mensal Desejada: R$",
        min_value=1.00,
        value=1500.00,
        step=100.00
    )

    if st.button("Simular Tempo"):
        if preco_cota_atual <= 0 or rendimento_por_cota <= 0:
            st.error("Preço da cota e rendimento devem ser maiores que zero.")
            return
        
        # Início da Simulação
        meses = 0
        MAX_MESES = 600 # Limite de 50 anos
        
        # Número inicial de cotas
        cotas = math.floor(aporte_inicial / preco_cota_atual)
        
        # Renda atual gerada pelo aporte inicial
        renda_atual = cotas * rendimento_por_cota
        
        # Verifica se a meta já foi atingida
        if renda_atual >= renda_alvo:
            st.success(f"🎉 Sua renda inicial de **R$ {formatar_pt_br(renda_atual)}** já atinge ou supera a meta!")
            return

        with st.spinner('Simulando o efeito dos juros compostos...'):
            while renda_atual < renda_alvo and meses < MAX_MESES:
                meses += 1
                
                # 1. Renda do mês (o dividendo)
                renda_do_mes = cotas * rendimento_por_cota
                
                # 2. Dinheiro para reinvestir: renda do mês + novo aporte
                fundos_reinvestimento = renda_do_mes + aporte_mensal
                
                # 3. Novas cotas compradas
                novas_cotas = math.floor(fundos_reinvestimento / preco_cota_atual)
                
                # 4. Atualiza o total de cotas e a renda atual
                cotas += novas_cotas
                renda_atual = cotas * rendimento_por_cota
        
        # --- Resultados da Simulação ---
        
        if meses < MAX_MESES:
            anos = meses // 12
            meses_restantes = meses % 12
            
            st.success("--- 🎉 META ATINGIDA! ---")
            st.markdown(f"#### Com seus aportes e reinvestimento, você atingirá a meta de **R$ {formatar_pt_br(renda_alvo)}** em:")
            
            col_res1, col_res2 = st.columns(2)
            with col_res1:
                 st.metric("Tempo Total (Meses)", f"{meses} meses")
            with col_res2:
                 st.metric("Tempo Total (Anos/Meses)", f"{anos} anos e {meses_restantes} meses")
                 
            st.info(f"Cotas Totais Necessárias: **{cotas:,.0f} cotas**".replace(",", "."))
            
        else:
            st.warning("⚠️ Aviso: A simulação atingiu o limite de 50 anos. Considere aumentar o aporte mensal ou o aporte inicial para acelerar a meta.")


# --- Execução do App com base na seleção do menu ---

if modo_calculo == "1. Simular Lucro Mensal":
    simular_lucro(ticker, rendimento_por_cota, preco_cota_atual)
elif modo_calculo == "2. Calcular Investimento Necessário":
    calcular_investimento(ticker, rendimento_por_cota, preco_cota_atual)
elif modo_calculo == "3. Simular Tempo para a Meta":
    calcular_tempo_para_meta(ticker, rendimento_por_cota, preco_cota_atual)