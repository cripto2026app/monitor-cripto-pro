import streamlit as st
import yfinance as yf
import pandas as pd
import re
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlencode, quote


st.set_page_config(page_title="Monitor Cripto Pro", page_icon="🚀", layout="wide")

MOEDAS = {
    "Bitcoin (BTC)": "BTC-USD",
    "Ethereum (ETH)": "ETH-USD",
    "Solana (SOL)": "SOL-USD",
    "BNB (BNB)": "BNB-USD",
    "XRP (Ripple)": "XRP-USD",
    "Cardano (ADA)": "ADA-USD",
    "Dogecoin (DOGE)": "DOGE-USD",
    "Avalanche (AVAX)": "AVAX-USD",
    "Chainlink (LINK)": "LINK-USD",
    "Tether (USDT)": "USDT-USD"
}

PERIODOS = {
    "7 dias": "7d",
    "1 mês": "1mo",
    "1 ano": "1y"
}

@st.cache_data(ttl=3600)
def traduzir_texto(texto):
    try:
        return GoogleTranslator(source="auto", target="pt").translate(texto)
    except Exception:
        return texto

def validar_carteira(rede, endereco):
    endereco = endereco.strip()
    if rede == "Bitcoin (BTC)":
        return bool(re.match(r"^(1|3)[a-km-zA-HJ-NP-Z1-9]{25,34}$", endereco) or re.match(r"^bc1[a-zA-HJ-NP-Z0-9]{25,62}$", endereco))
    elif rede == "Ethereum / EVM (MetaMask, Trust)":
        return bool(re.match(r"^0x[a-fA-F0-9]{40}$", endereco))
    elif rede == "Solana (Phantom)":
        return bool(re.match(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", endereco))
    return False

st.sidebar.title("⚙️ Configurações")
moeda_nome = st.sidebar.selectbox("Escolha a Criptomoeda:", list(MOEDAS.keys()))
periodo_nome = st.sidebar.radio("Período do Gráfico:", list(PERIODOS.keys()))

if st.sidebar.button("🔄 Atualizar Cotações"):
    st.rerun()

ticker_moeda = MOEDAS[moeda_nome]
periodo_codigo = PERIODOS[periodo_nome]

ativo = yf.Ticker(ticker_moeda)
hist_grafico = ativo.history(period=periodo_codigo)
hist_analise = ativo.history(period="1mo")
hist_dolar = yf.Ticker("USDBRL=X").history(period="5d")

preco_usd = hist_analise["Close"].iloc[-1]
cotacao_dolar = hist_dolar["Close"].iloc[-1]
preco_brl = preco_usd * cotacao_dolar
hist_brl = hist_grafico["Close"] * cotacao_dolar

volume_hoje = hist_analise["Volume"].iloc[-1]
volume_medio = hist_analise["Volume"].tail(20).mean()
forca_volume = ((volume_hoje / volume_medio) - 1) * 100 if volume_medio > 0 else 0

media_20d = hist_analise["Close"].tail(20).mean()
variacao_hoje = ((hist_analise["Close"].iloc[-1] / hist_analise["Close"].iloc[-2]) - 1) * 100

delta = hist_analise["Close"].diff()
ganhos = delta.where(delta > 0, 0.0).tail(14).mean()
perdas = -delta.where(delta < 0, 0.0).tail(14).mean()
rs = ganhos / perdas if perdas > 0 else 100
rsi = 100 - (100 / (1 + rs))

perdas = -delta.where(delta < 0, 0.0).tail(14).mean()
rs = ganhos / perdas if perdas > 0 else 100
rsi = 100 - (100 / (1 + rs))

st.title(f"🚀 Painel Cripto: {moeda_nome}")

with st.expander("📲 Baixar / Instalar o Monitor Cripto Pro no seu Celular"):
    st.write("Este aplicativo roda direto no navegador sem ocupar memória! Siga os 2 passos rápidos para criar o ícone na sua tela inicial:")
    col_inst1, col_inst2 = st.columns(2)
    with col_inst1:
        st.success("**🤖 No Android (Chrome):**\n\n1. Toque nos **três pontinhos (⋮)** no canto superior direito.\n2. Toque em **'Adicionar à tela inicial'** (ou *Instalar aplicativo*).")
    with col_inst2:
        st.info("**🍎 No iPhone (Safari):**\n\n1. Toque no ícone de **Compartilhar** (quadrado com seta para cima).\n2. Role e toque em **'Adicionar à Tela de Início'**.")






col1, col2, col3 = st.columns(3)
col1.metric(label="Preço em Reais (BRL)", value=f"R$ {preco_brl:,.2f}", delta=f"{variacao_hoje:.2f}% (24h)")
col2.metric(label="Preço em Dólar (USD)", value=f"US$ {preco_usd:,.2f}")
col3.metric(label="Dólar Comercial Hoje", value=f"R$ {cotacao_dolar:,.2f}")

st.divider()

aba1, aba2, aba3, aba4, aba5, aba6, aba7, aba8, aba9, aba10 = st.tabs([
    "💳 Comprar Cripto",
    "📡 Radar de Mercado",
    "📊 10 Moedas",
    "📰 Notícias",
    "📈 Gráfico & Alerta",
    "💼 Minha Carteira",
    "🔄 Conversor",
    "🎓 Educação & Renda Fixa",
    "🎯 Monitor de Trade (5%)",
    "⛓️ Rastreador Blockchain"
])




with aba1:
    st.subheader("🇧🇷 Comprar Cripto com PIX via Corretoras Parceiras")
    st.write("Escolha sua corretora favorita, deposite via PIX instantâneo em Reais e transfira para sua carteira:")

    col_parc1, col_parc2 = st.columns(2)

    with col_parc1:
        st.link_button(
            "🟢 Comprar com PIX na Foxbit",
            url="https://foxbit.com.br",
            type="primary",
            width="stretch"
        )
        st.caption("Corretora brasileira com depósito PIX 24h.")

    with col_parc2:
        st.link_button(
            "🟡 Comprar com PIX na Binance",
            url="https://www.binance.com/activity/referral-entry/CPA?ref=CPA_006AVB7TQX",
            width="stretch"
        )
        st.caption("Maior liquidez global e taxas reduzidas.")

    st.divider()

    st.subheader("💳 Comprar Cripto Direto para Sua Carteira (Autocustódia)")
    st.write("Cole o endereço da sua carteira abaixo. O pagamento é processado via provedor internacional e as moedas caem direto na blockchain no seu endereço.")

    c_comp1, c_comp2 = st.columns(2)
    with c_comp1:
        rede_escolhida = st.selectbox(
            "1. Selecione a Rede / Carteira de Destino:",
            ("Bitcoin (BTC)", "Ethereum / EVM (MetaMask, Trust)", "Solana (Phantom)")
        )
        valor_compra_brl = st.number_input(
            "2. Valor que deseja comprar (R$):",
            min_value=50.0,
            value=200.0,
            step=50.0
        )

    with c_comp2:
        endereco_carteira = st.text_input(
            "3. Cole o endereço público da sua carteira:",
            placeholder="Ex: bc1q... (Bitcoin) | 0x... (MetaMask) | So1... (Phantom)"
        )

        mapa_simbolo = {
            "Bitcoin (BTC)": "BTC",
            "Ethereum / EVM (MetaMask, Trust)": "ETH",
            "Solana (Phantom)": "SOL"
        }
        simbolo_compra = mapa_simbolo[rede_escolhida]

        if endereco_carteira:
            if validar_carteira(rede_escolhida, endereco_carteira):
                st.success(f"✅ Endereço válido para a rede **{rede_escolhida}**!")
                params_moonpay = urlencode({
                    "currencyCode": simbolo_compra.lower(),
                    "walletAddress": endereco_carteira.strip(),
                    "baseCurrencyCode": "brl",
                    "baseCurrencyAmount": int(valor_compra_brl)
                })
                url_checkout = f"https://moonpay.com?{params_moonpay}"
                st.link_button(
                    f"🚀 Pagar R$ {valor_compra_brl:,.2f} e Receber {simbolo_compra} na Carteira",
                    url=url_checkout,
                    width="stretch"
                )
                st.caption("🔒 Você será redirecionado ao ambiente seguro do provedor para concluir o pagamento e a verificação de identidade (KYC).")
            else:
                st.error(f"❌ Esse endereço não parece ser válido para **{rede_escolhida}**. Confira se copiou corretamente e não misturou as redes!")
        else:
            st.info("👆 Cole o endereço da sua carteira acima para liberar o botão de compra.")

with aba2:
    st.subheader(f"📡 Leitura de Fluxo e Tendência: {moeda_nome}")
    st.caption("⚠️ Aviso: Esta leitura é baseada em matemática e volume histórico. Não é garantia de lucro nem recomendação financeira.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Volume Negociado (24h)", f"US$ {volume_hoje:,.0f}", delta=f"{forca_volume:.1f}% vs média")
    c2.metric("Média de Preço (20 dias)", f"R$ {media_20d * cotacao_dolar:,.2f}")
    c3.metric("Índice de Força (RSI)", f"{rsi:.1f} / 100")

    st.divider()
    st.subheader("🔎 O que os números indicam agora:")

    if forca_volume > 25 and variacao_hoje > 0:
        st.success("🟢 **FORTE ENTRADA DE DINHEIRO:** O volume está muito acima da média com preço subindo. Indica força compradora atuando agora.")
    elif forca_volume > 25 and variacao_hoje < 0:
        st.error("🔴 **FORTE SAÍDA DE DINHEIRO:** O volume está muito acima da média com preço caindo. Indica pressão forte de venda.")
    else:
        st.info("🟡 **FLUXO NORMAL:** O volume de negociação está dentro do padrão dos últimos dias, sem movimentos extremos de baleias.")

    if preco_usd > media_20d:
        st.write("📈 **Tendência de Curto Prazo (Alta):** O preço atual está **acima** da média dos últimos 20 dias.")
    else:
        st.write("📉 **Tendência de Curto Prazo (Baixa):** O preço atual está **abaixo** da média dos últimos 20 dias.")

    if rsi >= 70:
        st.warning("⚠️ **Atenção (Sobrecompra):** A moeda subiu muito rápido (RSI acima de 70). Historicamente, cresce o risco de uma realização de lucro (queda).")
    elif rsi <= 30:
        st.success("💡 **Atenção (Sobrevenda):** A moeda caiu muito rápido (RSI abaixo de 30). Historicamente, costuma atrair compradores buscando preço descontado.")
    else:
        st.write("⚖️ **Equilíbrio (RSI Neutro):** Não há sinal de exagero na subida nem na queda no momento.")

with aba3:
    st.subheader("📊 Comparativo Rápido das 10 Criptomoedas")
    st.write("Veja o desempenho de todas as moedas juntas para identificar quem está liderando o dia:")
    
    if st.button("Carregar Tabela Comparativa"):
        with st.spinner("Buscando cotações de todas as moedas..."):
            lista_resumo = []
            for nome, simbolo in MOEDAS.items():
                try:
                    dados_m = yf.Ticker(simbolo).history(period="2d")
                    p_usd = dados_m["Close"].iloc[-1]
                    p_ant = dados_m["Close"].iloc[-2]
                    var_24 = ((p_usd / p_ant) - 1) * 100
                    p_brl = p_usd * cotacao_dolar
                    lista_resumo.append({
                        "Criptomoeda": nome,
                        "Preço (R$)": f"R$ {p_brl:,.2f}",
                        "Preço (US$)": f"US$ {p_usd:,.2f}",
                        "Variação 24h": f"{var_24:+.2f}%"
                    })
                except Exception:
                    continue
            st.dataframe(pd.DataFrame(lista_resumo), width="stretch", hide_index=True)

with aba4:
    st.subheader(f"📰 Notícias do Mercado Cripto: Brasil & Mundo")
    st.write("Acompanhe as principais manchetes nacionais e internacionais em tempo real:")

    col_br, col_mundo = st.columns(2)

    with col_br:
        st.markdown("### 🇧🇷 Mercado Brasil")
        fontes_rss = [
            ("Livecoins", "https://" + "livecoins.com.br/feed/"),
            ("Cointelegraph Brasil", "https://" + "https://cointelegraph.com")
        ]
        carregou_br = False
        for nome_portal, url_feed in fontes_rss:
            try:
                req = urllib.request.Request(url_feed, headers={"User-Agent": "Mozilla/5.0"})
                xml_data = urllib.request.urlopen(req, timeout=10).read()
                root = ET.fromstring(xml_data)
                itens = root.findall(".//item")[:5]

                if itens:
                    for item in itens:
                        titulo = item.find("title").text
                        link_url = item.find("link").text
                        with st.container(border=True):
                            st.markdown(f"**{titulo}**")
                            st.caption(f"Fonte: {nome_portal}")
                            st.markdown(f"[Ler matéria completa]({link_url})")
                    carregou_br = True
                    break
            except Exception:
                continue

        if not carregou_br:
            st.info("Notícias do Brasil indisponíveis no momento.")

    with col_mundo:
        st.markdown(f"### 🌎 Mundo ({moeda_nome})")
        noticias_globais = ativo.news
        if noticias_globais:
            for item in noticias_globais[:5]:
                conteudo = item.get("content", item)
                titulo_en = conteudo.get("title") or item.get("title", "")
                publicador = conteudo.get("provider", {}).get("displayName") or item.get("publisher", "Yahoo Finance")
                link_url = conteudo.get("canonicalUrl", {}).get("url") or item.get("link", "#")

                if titulo_en:
                    with st.container(border=True):
                        st.markdown(f"**{titulo_en}**")
                        st.caption(f"Fonte: {publicador}")
                        if link_url and link_url != "#":
                            st.markdown(f"[Read full article]({link_url})")
        else:
            st.info("Nenhuma notícia internacional recente encontrada para esta moeda.")




        



with aba5:
    st.subheader(f"📈 Evolução de Preço ({periodo_nome}) e Alerta")
    st.line_chart(hist_brl, color="#F7931A")

    st.divider()
    st.subheader("🔔 Configurar Alerta de Preço Alvo")
    c_alerta1, c_alerta2 = st.columns(2)
    with c_alerta1:
        preco_alvo = st.number_input(
            f"Defina seu preço alvo para {moeda_nome} (em R$):",
            min_value=0.01,
            value=float(round(preco_brl * 1.05, 2)),
            step=10.0
        )
    with c_alerta2:
        st.write("")
        st.write("")
        diferenca_pct = ((preco_alvo / preco_brl) - 1) * 100
        if preco_brl >= preco_alvo:
            st.success(f"🎯 **ALVO ATINGIDO!** O preço atual (R$ {preco_brl:,.2f}) já igualou ou ultrapassou seu alvo!")
        else:
            st.info(f"⏳ Faltam **{diferenca_pct:.2f}%** de alta para atingir seu alvo de R$ {preco_alvo:,.2f}.")

with aba6:
    st.subheader("💼 Simulador e Calculadora de Carteira")
    st.write("Calcule o valor atual das suas moedas e veja seu lucro ou prejuízo:")

    c_cart1, c_cart2 = st.columns(2)
    with c_cart1:
        qtd_moedas = st.number_input(
            f"Quantidade de {moeda_nome} que você possui:",
            min_value=0.0,
            value=0.05,
            step=0.01,
            format="%.6f"
        )
    with c_cart2:
        preco_medio_compra = st.number_input(
            "Preço médio que você pagou por unidade (em R$):",
            min_value=0.0,
            value=float(round(preco_brl * 0.90, 2)),
            step=10.0
        )

    valor_atual_carteira = qtd_moedas * preco_brl
    valor_investido = qtd_moedas * preco_medio_compra
    lucro_prejuizo = valor_atual_carteira - valor_investido
    rentabilidade = ((valor_atual_carteira / valor_investido) - 1) * 100 if valor_investido > 0 else 0

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Saldo Atual na Carteira", f"R$ {valor_atual_carteira:,.2f}")
    m2.metric("Total Investido", f"R$ {valor_investido:,.2f}")
    m3.metric("Lucro / Prejuízo", f"R$ {lucro_prejuizo:,.2f}", delta=f"{rentabilidade:+.2f}%")

with aba7:
    st.subheader("🧮 Conversor Rápido (Real ↔ Cripto)")
    tipo_conversao = st.radio(
        "Escolha o sentido da conversão:",
        ("Converter Reais (R$) para Cripto", "Converter Cripto para Reais (R$)"),
        horizontal=True
    )

    if tipo_conversao == "Converter Reais (R$) para Cripto":
        valor_em_reais = st.number_input("Digite o valor em Reais (R$):", min_value=1.0, value=500.0, step=50.0)
        qtd_convertida = valor_em_reais / preco_brl
        st.success(f"💰 **R$ {valor_em_reais:,.2f}** equivalem a **{qtd_convertida:.8f} {moeda_nome}**")
    else:
        qtd_para_reais = st.number_input(f"Digite a quantidade de {moeda_nome}:", min_value=0.000001, value=1.0, step=0.1, format="%.6f")
        valor_convertido_brl = qtd_para_reais * preco_brl
        st.success(f"🪙 **{qtd_para_reais:.6f} {moeda_nome}** equivalem a **R$ {valor_convertido_brl:,.2f}**")

with aba8:
    st.subheader("🎓 Educação Financeira, Renda Fixa e Fundos Imobiliários")
    st.caption("⚠️ Aviso Educativo: Este conteúdo é estritamente educacional e não constitui recomendação de compra ou venda de valores mobiliários.")

    st.markdown("### 🧱 Os 3 Pilares de uma Carteira Equilibrada")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.info("**1. Renda Fixa (Segurança)**\n\nIdeal para reserva de emergência e objetivos de curto prazo. Exemplos: Tesouro Selic e CDBs com liquidez diária.")
    with p2:
        st.success("**2. Fundos Imobiliários (Renda Mensal)**\n\nCotas de imóveis e papéis imobiliários negociados na Bolsa (B3) que pagam dividendos mensais isentos de IR para pessoa física.")
    with p3:
        st.warning("**3. Criptomoedas (Crescimento)**\n\nAtivos digitais de alta volatilidade e potencial de valorização no longo prazo, como Bitcoin, Ethereum e Solana.")

    st.divider()
    st.subheader("🧮 Simulador de Juros Compostos (Renda Fixa / FIIs)")
    c_sim1, c_sim2, c_sim3 = st.columns(3)
    with c_sim1:
        aporte_mensal = st.number_input("Investimento por mês (R$):", min_value=50.0, value=300.0, step=50.0)
    with c_sim2:
        taxa_anual = st.number_input("Rentabilidade estimada ao ano (%):", min_value=1.0, max_value=30.0, value=11.0, step=0.5)
    with c_sim3:
        anos = st.slider("Tempo investindo (anos):", min_value=1, max_value=20, value=5)

    taxa_mensal = (1 + (taxa_anual / 100)) ** (1 / 12) - 1
    meses = anos * 12
    total_investido_jc = aporte_mensal * meses
    montante_final = aporte_mensal * (((1 + taxa_mensal) ** meses - 1) / taxa_mensal)
    lucro_juros = montante_final - total_investido_jc

    r1, r2, r3 = st.columns(3)
    r1.metric("Total que Saiu do Seu Bolso", f"R$ {total_investido_jc:,.2f}")
    r2.metric("Ganho Só com Juros", f"R$ {lucro_juros:,.2f}")
    r3.metric(f"Patrimônio em {anos} anos", f"R$ {montante_final:,.2f}")

    st.divider()
    st.subheader("🏦 Conta Digital, Investimentos & Renda Extra")
    st.write("Abra sua conta gratuita para investir em Renda Fixa ou comece a empreender e ganhar renda extra com a Ton:")

    b_par = chr(47)
    url_inter = "https:" + b_par + b_par + "inter-co.onelink.me" + b_par + "Qyu7" + b_par + "ste2n6tb"
    url_ton_maq = "https:" + b_par + b_par + "ton.com.br" + b_par + "checkout" + b_par + "cart" + b_par + "?utm_source=revendedor&utm_medium=invite_share&userAnticipation=0&productId=TONMEGA_TIER_SMART_POS&userTag=tonmega_tier&referrer=5DFA33D6-7054-4EBE-B574-12E3B84A20CD"
    url_ton_renda = "https:" + b_par + b_par + "www." + "ton.com.br" + b_par + "renda-ton?utm_partner_id=45bfe410-33fc-4da4-a033-91c2acf31cc7&utm_source=indique_um_parceiro_nov22&utm_term=45bfe410-33fc-4da4-a033-91c2acf31cc7"

    col_par1, col_par2, col_par3 = st.columns(3)
    with col_par1:
        st.link_button("🧡 Conta Grátis Banco Inter", url=url_inter, type="primary", width="stretch")
        st.caption("Conta sem taxas, Renda Fixa, FIIs e cashback.")

    with col_par2:
        st.link_button("💚 Maquininha Ton (73% OFF)", url=url_ton_maq, width="stretch")
        st.caption("Melhores taxas para autônomos e lojas.")

    with col_par3:
        st.link_button("💸 Renda Extra com a Ton", url=url_ton_renda, width="stretch")
        st.caption("Indique maquininhas sem precisar de CNPJ.")

    st.divider()
    st.subheader("🏢 Cotações de Fundos Imobiliários (FIIs) na B3")
    if st.button("Atualizar Preços dos FIIs"):
        with st.spinner("Consultando Bolsa Brasileira (B3)..."):
            fiis = {
                "MXRF11 (Maxi Renda - Papel)": "MXRF11.SA",
                "HGLG11 (CSHG Logística - Galpões)": "HGLG11.SA",
                "XPML11 (XP Malls - Shoppings)": "XPML11.SA",
                "KNCR11 (Kinea Rendimentos - Papel)": "KNCR11.SA"
            }
            dados_fiis = []
            for nome_fii, ticker_fii in fiis.items():
                try:
                    hist_fii = yf.Ticker(ticker_fii).history(period="2d")
                    preco_fii = hist_fii["Close"].iloc[-1]
                    var_fii = ((hist_fii["Close"].iloc[-1] / hist_fii["Close"].iloc[-2]) - 1) * 100
                    dados_fiis.append({
                        "Fundo Imobiliário (B3)": nome_fii,
                        "Cotação Atual (R$)": f"R$ {preco_fii:,.2f}",
                        "Variação Hoje": f"{var_fii:+.2f}%"
                    })
                except Exception:
                    pass
            if dados_fiis:
                st.dataframe(pd.DataFrame(dados_fiis), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("📚 Livros e Leitura Recomendada")
    st.caption("Links oficiais de parceiro Amazon e Shopee:")

    b_amz = chr(47)
    p_amz = "https:" + b_amz + b_amz
    url_amz_livro = p_amz + "amzn.to" + b_amz + "4aeYLqa"
    url_amz_geral = p_amz + "www." + "amazon.com.br?&linkCode=ll2&tag=ed2131-20&linkId=168a1ac3dd55442dd498a96eee6b983f&ref_=as_li_ss_tl"
    url_shp_geral = p_amz + "s.shopee" + ".com.br" + b_amz + "3LTPm7NV7a"

    col_amz1, col_amz2, col_shp = st.columns(3)
    with col_amz1:
        st.link_button("📖 Livro: Mente Milionária (Amazon)", url=url_amz_livro, width="stretch")
    with col_amz2:
        st.link_button("🛒 Mais Livros na Amazon", url=url_amz_geral, width="stretch")
    with col_shp:
        st.link_button("🧡 Livros e Ofertas na Shopee", url=url_shp_geral, width="stretch")




 

    st.divider()
    st.subheader("📺 TV Educação Financeira, Aulas & Canais ao Vivo")
    st.write("Assista às transmissões de notícias do mercado financeiro, escolha aulas por tema ou cole qualquer link do YouTube:")

    yt_v = "https://" + "youtu.be/"
    yt_c = "https://" + "www.youtube" + ".com/"

    programacao_tv = {
        "🔴 Canais ao Vivo (Mercado & Economia)": {},
        "💰 Canal 1: Educação Financeira & Renda Fixa": {
            "Banco Central — Educação Financeira para Transformar Vidas": yt_v + "tlP8CboHMTo",
            "Minuto B3 — 3 Passos para Começar a Investir": yt_v + "Z-s-FdB3Lvg",
            "Minuto B3 — O que Saber Antes de Começar a Investir": yt_v + "7V8Y7qGLI9c",
            "Tesouro Direto — Aula Completa (Selic, IPCA+ e Prefixado)": yt_v + "5OZHkRC2ffo",
            "Banco Central — Planejamento, Poupança e Crédito": yt_v + "BcjojHO5840"
        },
        "🏢 Canal 2: Fundos Imobiliários (FIIs)": {
            "B3 Descomplica — O que São Fundos Imobiliários (FIIs)?": yt_v + "luMFN_oQKNA",
            "Guia Completo — Como Começar a Investir em FIIs": yt_v + "AZcsRjXch_0",
            "7 Dicas Essenciais para Investir em Fundos Imobiliários": yt_v + "8JDghLUvxG8"
        },
        "🚀 Canal 3: Criptomoedas & Segurança": {
            "Aula Completa sobre Criptomoedas para Iniciantes": yt_v + "eVPTw_g1qog",
            "Segurança Digital e Proteção de Criptomoedas": yt_v + "WWdGVIb7ZOg",
            "Criptomoedas São Seguras? Como Evitar Golpes": yt_v + "jne68JE6hvM",
            "Como Manter Suas Criptomoedas Protegidas": yt_v + "QENUodNgkC4"
        },
        "▶️ Modo Livre: Colar Qualquer Link do YouTube": {}
    }

    col_tv1, col_tv2 = st.columns([1, 2])
    with col_tv1:
        canal_selecionado = st.radio("📡 Selecione o Canal:", list(programacao_tv.keys()))

    with col_tv2:
        if canal_selecionado == "🔴 Canais ao Vivo (Mercado & Economia)":
            b = chr(47)
            proto = "https:" + b + b
            dom = "www." + "youtube" + ".com" + b
            canais_ao_vivo = {
                "🇧🇷 Times Brasil CNBC (Negócios e Mercado)": proto + dom + "@otimesbrasil" + b + "streams",
                "🇧🇷 CNN Brasil Money (Mercado Financeiro)": proto + dom + "@cnnbrmoney" + b + "streams",
                "🇧🇷 Jovem Pan News (Notícias e Economia)": proto + dom + "@jovempannews" + b + "streams",
                "🌎 Bloomberg Television (Mercado Global)": proto + dom + "@markets" + b + "streams"
            }
            emissora = st.selectbox("📺 Escolha a Emissora:", list(canais_ao_vivo.keys()))
            url_grade = canais_ao_vivo[emissora]

            st.info("📡 Clique no link abaixo para abrir o sinal ao vivo oficial da emissora no YouTube:")
            st.link_button(f"🔴 Assistir {emissora.split(' (')[0]} ao Vivo", url=url_grade, type="primary", width="stretch")

        elif canal_selecionado == "▶️ Modo Livre: Colar Qualquer Link do YouTube":
            link_personalizado = st.text_input("Cole o link de qualquer vídeo ou live do YouTube:", placeholder="Ex: https://youtu.be...")
            if link_personalizado:
                st.video(link_personalizado)
            else:
                st.info("👆 Cole um link do YouTube acima para reproduzir direto na tela do aplicativo.")
        else:
            lista_aulas = programacao_tv[canal_selecionado]
            aula_escolhida = st.selectbox("🎬 Escolha o Programa / Aula:", list(lista_aulas.keys()))
            st.video(lista_aulas[aula_escolhida])

    st.caption("💡 Dica: Nos canais gravados (1, 2 e 3) e no Modo Livre, o vídeo roda direto aqui dentro do aplicativo.")

with aba9:
    col_t1, col_t2 = st.columns([3, 1])
    with col_t1:
        st.subheader(f"🎯 Monitor de Trade Pro (Múltiplas Entradas & Alvo 5%) — {moeda_nome}")
    with col_t2:
        if st.button("🔄 Atualizar Cotação", width="stretch"):
            st.rerun()

    st.caption("⚠️ Ferramenta matemática de apoio e monitoramento. Criptomoedas possuem alta volatilidade; gerencie seu risco.")

    st.markdown("#### 1. Registro de Entradas (Preço Médio Automático)")
    st.write("Preencha até 3 compras (preço em R$ e valor investido em R$). Deixe `0.00` nas entradas não usadas:")

    col_e1, col_e2, col_e3 = st.columns(3)
    with col_e1:
        p1 = st.number_input("💵 Preço Entrada 1 (R$):", min_value=0.0, value=float(round(preco_brl, 2)), step=10.0, format="%.2f")
        v1 = st.number_input("💰 Valor Entrada 1 (R$):", min_value=0.0, value=500.0, step=50.0, format="%.2f")
    with col_e2:
        p2 = st.number_input("💵 Preço Entrada 2 (R$):", min_value=0.0, value=0.0, step=10.0, format="%.2f")
        v2 = st.number_input("💰 Valor Entrada 2 (R$):", min_value=0.0, value=0.0, step=50.0, format="%.2f")
    with col_e3:
        p3 = st.number_input("💵 Preço Entrada 3 (R$):", min_value=0.0, value=0.0, step=10.0, format="%.2f")
        v3 = st.number_input("💰 Valor Entrada 3 (R$):", min_value=0.0, value=0.0, step=50.0, format="%.2f")

    qtd_total = (v1 / p1 if p1 > 0 else 0) + (v2 / p2 if p2 > 0 else 0) + (v3 / p3 if p3 > 0 else 0)
    valor_investido = v1 + v2 + v3
    preco_medio = (valor_investido / qtd_total) if qtd_total > 0 else float(preco_brl)

    st.markdown("#### 2. Alvo, Stop Loss & Alarme Sonoro")
    col_cfg1, col_cfg2, col_cfg3, col_cfg4 = st.columns(4)
    with col_cfg1:
        meta_lucro_pct = st.slider("🎯 Meta Final (%):", min_value=1.0, max_value=15.0, value=5.0, step=0.5)
    with col_cfg2:
        stop_loss_pct = st.slider("🛑 Stop Loss (%):", min_value=1.0, max_value=10.0, value=2.5, step=0.5)
    with col_cfg3:
        taxa_corretora_pct = st.number_input("🏦 Taxa Total (%):", min_value=0.0, max_value=2.0, value=0.20, step=0.05)
    with col_cfg4:
        ativar_som = st.checkbox("🔔 Alarme Sonoro", value=True, help="Toca um aviso sonoro se atingir o alvo ou stop")

    fmt_moeda = ",.2f" if preco_brl >= 10 else ",.4f"
    taxa_ida_volta_pct = taxa_corretora_pct * 2
    preco_alvo_parcial = preco_medio * (1 + (((meta_lucro_pct / 2) + taxa_ida_volta_pct) / 100))
    preco_alvo = preco_medio * (1 + ((meta_lucro_pct + taxa_ida_volta_pct) / 100))
    preco_stop = preco_medio * (1 - (stop_loss_pct / 100))
    variacao_atual_pct = ((preco_brl - preco_medio) / preco_medio) * 100 if preco_medio > 0 else 0.0
    lucro_liquido_pct = variacao_atual_pct - taxa_ida_volta_pct
    resultado_reais = valor_investido * (lucro_liquido_pct / 100)
    falta_para_alvo_pct = (meta_lucro_pct + taxa_ida_volta_pct) - variacao_atual_pct


    st.divider()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Preço Médio / Atual", f"R$ {preco_medio:{fmt_moeda}}", f"Atual: R$ {preco_brl:{fmt_moeda}}")
    m2.metric(f"🎯 Alvo Líq. (+{meta_lucro_pct:.1f}%)", f"R$ {preco_alvo:{fmt_moeda}}", f"Parcial (+{meta_lucro_pct/2:.1f}%): R$ {preco_alvo_parcial:{fmt_moeda}}")
    m3.metric(f"🛑 Preço de Stop (-{stop_loss_pct:.1f}%)", f"R$ {preco_stop:{fmt_moeda}}")
    m4.metric("Resultado Líquido Atual", f"R$ {resultado_reais:+,.2f}", f"{lucro_liquido_pct:+.2f}% líq.")

    if valor_investido > 0:
        lucro_parcial_reais = (valor_investido * 0.5) * ((meta_lucro_pct / 2) / 100)
        lucro_segunda_metade = (valor_investido * 0.5) * (meta_lucro_pct / 100)
        st.caption(f"💡 **Plano de Saída em 2 Etapas (Já descontando taxa de compra + venda de {taxa_ida_volta_pct:.2f}%):** Vender 50% ({qtd_total/2:.6f} un.) em **R$ {preco_alvo_parcial:{fmt_moeda}}** (+R$ {lucro_parcial_reais:,.2f} líq.) e os outros 50% em **R$ {preco_alvo:{fmt_moeda}}** (+R$ {lucro_segunda_metade:,.2f} líq. | Total livre: **+R$ {lucro_parcial_reais + lucro_segunda_metade:,.2f}**).")


    som_js = """
    <script>
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(880, ctx.currentTime);
    osc.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.4);
    </script>
    """

    if valor_investido > 0:
        if preco_brl >= preco_alvo:
            st.markdown(f"""
            <div style="background-color:#0f5132; border:2px solid #20c997; border-radius:12px; padding:16px; text-align:center; margin-bottom:12px;">
                <h3 style="color:#ffffff; margin:0;">🚀 ALVO FINAL ATINGIDO (+{meta_lucro_pct:.1f}%)!</h3>
                <p style="color:#d1e7dd; font-size:16px; margin:6px 0 0 0;">
                    Preço Atual: <b>R$ {preco_brl:,.2f}</b> | Alvo: <b>R$ {preco_alvo:,.2f}</b> — Hora de realizar o lucro!
                </p>
            </div>
            """, unsafe_allow_html=True)
            if ativar_som:
                st.components.v1.html(som_js, height=0)

        elif preco_brl >= preco_alvo_parcial:
            st.markdown(f"""
            <div style="background-color:#664d03; border:2px solid #ffc107; border-radius:12px; padding:16px; text-align:center; margin-bottom:12px;">
                <h3 style="color:#ffffff; margin:0;">💰 ALVO PARCIAL ATINGIDO (+{meta_lucro_pct/2:.1f}%)!</h3>
                <p style="color:#fff3cd; font-size:16px; margin:6px 0 0 0;">
                    Considere vender 50% (<b>{qtd_total/2:.6f} un.</b>) em <b>R$ {preco_alvo_parcial:,.2f}</b> e mover seu Stop para o zero a zero!
                </p>
            </div>
            """, unsafe_allow_html=True)

        elif preco_brl <= preco_stop:
            st.markdown(f"""
            <div style="background-color:#842029; border:2px solid #f5c2c7; border-radius:12px; padding:16px; text-align:center; margin-bottom:12px;">
                <h3 style="color:#ffffff; margin:0;">🚨 ALERTA DE STOP LOSS (-{stop_loss_pct:.1f}%)!</h3>
                <p style="color:#f8d7da; font-size:16px; margin:6px 0 0 0;">
                    Preço Atual: <b>R$ {preco_brl:,.2f}</b> atingiu seu limite de proteção em <b>R$ {preco_stop:,.2f}</b>.
                </p>
            </div>
            """, unsafe_allow_html=True)
            if ativar_som:
                st.components.v1.html(som_js, height=0)

        else:
            cor_borda = "#0dcaf0" if variacao_atual_pct >= 0 else "#fd7e14"
            status_texto = "🟢 OPERAÇÃO NO POSITIVO" if variacao_atual_pct >= 0 else "🟠 OPERAÇÃO EM CORREÇÃO (AGUARDANDO)"
            st.markdown(f"""
            <div style="background-color:#161b22; border:2px solid {cor_borda}; border-radius:12px; padding:14px; text-align:center; margin-bottom:12px;">
                <h4 style="color:{cor_borda}; margin:0;">{status_texto}</h4>
                <p style="color:#e6edf3; font-size:15px; margin:6px 0 0 0;">
                    Faltam <b>{falta_para_alvo_pct:.2f}%</b> para o alvo final (<b>R$ {preco_alvo:,.2f}</b>) | Distância do Stop: <b>{abs(variacao_atual_pct + stop_loss_pct):.2f}%</b>
                </p>
            </div>
            """, unsafe_allow_html=True)

            progresso = max(0.0, min(1.0, variacao_atual_pct / meta_lucro_pct)) if variacao_atual_pct > 0 else 0.0
            st.progress(progresso)

        b_tr = chr(47)
        p_tr = "https:" + b_tr + b_tr
        st.caption("⚡ Executar ordem agora na corretora:")
        col_exec1, col_exec2 = st.columns(2)
        with col_exec1:
            st.link_button("🟡 Operar na Binance", url=p_tr + "accounts.binance" + ".com" + b_tr + "register?ref=https://www.binance.com/referral/mystery-box/br-mysterybox-r10/claim?ref=GRO_100047836_LH4O0", width="stretch")
        with col_exec2:
            st.link_button("🟠 Operar na Foxbit (Pix)", url=p_tr + "app.foxbit" + ".com.br" + b_tr + "register?ref=https://app.foxbit.com.br/register?ref=FABJZK3A36KW5B", width="stretch")


    st.divider()
    st.markdown("#### 3. Gráfico Profissional de Velas (Candlesticks) & Projeção de Repique")

    try:
        import plotly.graph_objects as go

        ticker_selecionado = MOEDAS[moeda_nome]
        df_trend = yf.Ticker(ticker_selecionado).history(period="7d", interval="1h")
        if not df_trend.empty:
            df_trend["Open_BRL"] = df_trend["Open"] * cotacao_dolar
            df_trend["High_BRL"] = df_trend["High"] * cotacao_dolar
            df_trend["Low_BRL"] = df_trend["Low"] * cotacao_dolar
            df_trend["Preco_BRL"] = df_trend["Close"] * cotacao_dolar
            df_trend["MM_Curta"] = df_trend["Preco_BRL"].rolling(window=9).mean()
            df_trend["MM_Longa"] = df_trend["Preco_BRL"].rolling(window=21).mean()

            desvio_20 = df_trend["Preco_BRL"].rolling(window=20).std()
            media_20 = df_trend["Preco_BRL"].rolling(window=20).mean()
            df_trend["Banda_Sup"] = media_20 + (2 * desvio_20)
            df_trend["Banda_Inf"] = media_20 - (2 * desvio_20)

            suporte_24h = df_trend["Low_BRL"].tail(24).min()
            resistencia_24h = df_trend["High_BRL"].tail(24).max()

            entrada_repique = max(suporte_24h, (media_20 - (1.8 * desvio_20)).iloc[-1])
            saida_repique = min(resistencia_24h, (media_20 + (1.8 * desvio_20)).iloc[-1])
            if entrada_repique >= preco_brl:
                entrada_repique = suporte_24h
            if saida_repique <= preco_brl:
                saida_repique = resistencia_24h

            queda_ate_entrada_pct = ((entrada_repique - preco_brl) / preco_brl) * 100
            alta_ate_saida_pct = ((saida_repique - preco_brl) / preco_brl) * 100
            amplitude_repique_pct = ((saida_repique - entrada_repique) / entrada_repique) * 100 if entrada_repique > 0 else 0.0

            delta_h = df_trend["Preco_BRL"].diff()
            ganhos_h = delta_h.where(delta_h > 0, 0.0).rolling(14).mean()
            perdas_h = -delta_h.where(delta_h < 0, 0.0).rolling(14).mean()
            rs_h = ganhos_h / perdas_h.replace(0, 0.0001)
            rsi_hora = 100 - (100 / (1 + rs_h)).iloc[-1]

            mm_curta_atual = df_trend["MM_Curta"].iloc[-1]
            mm_longa_atual = df_trend["MM_Longa"].iloc[-1]

            col_s1, col_s2 = st.columns(2)
            with col_s1:
                if mm_curta_atual > mm_longa_atual:
                    st.success("📈 **TENDÊNCIA DE ALTA:** Média rápida (9h) acima da lenta (21h).")
                else:
                    st.warning("📉 **TENDÊNCIA DE BAIXA:** Média rápida (9h) abaixo da lenta (21h).")
            with col_s2:
                if rsi_hora < 35:
                    st.success(f"🟢 **RSI Horário ({rsi_hora:.1f}):** Região sobrevendida (bom ponto para repique).")
                elif rsi_hora > 70:
                    st.error(f"🔴 **RSI Horário ({rsi_hora:.1f}):** Região esticada (risco de recuo).")
                else:
                    st.info(f"🟡 **RSI Horário ({rsi_hora:.1f}):** Zona neutra de negociação.")

            st.markdown("##### 🎯 Projeção Matemática de Oscilação & Repique (Curto Prazo)")
            r1, r2, r3 = st.columns(3)
            r1.metric("🟢 Zona de Entrada (Recuo)", f"R$ {entrada_repique:{fmt_moeda}}", f"{queda_ate_entrada_pct:+.2f}% do atual")
            r2.metric("🔵 Zona de Saída (Repique)", f"R$ {saida_repique:{fmt_moeda}}", f"{alta_ate_saida_pct:+.2f}% do atual")

            r3.metric("⚡ Margem do Canal", f"{amplitude_repique_pct:.2f}%", "Entre suporte e topo")

            fig = go.Figure()

            fig.add_trace(go.Candlestick(
                x=df_trend.index,
                open=df_trend["Open_BRL"],
                high=df_trend["High_BRL"],
                low=df_trend["Low_BRL"],
                close=df_trend["Preco_BRL"],
                name="Preço (Velas 1h)",
                increasing_line_color="#00C805",
                decreasing_line_color="#FF3B30"
            ))

            fig.add_trace(go.Scatter(x=df_trend.index, y=df_trend["MM_Curta"], line=dict(color="#00BFFF", width=1.5), name="Média Rápida (9h)"))
            fig.add_trace(go.Scatter(x=df_trend.index, y=df_trend["MM_Longa"], line=dict(color="#FFA500", width=1.5), name="Média Lenta (21h)"))
            fig.add_trace(go.Scatter(x=df_trend.index, y=df_trend["Banda_Sup"], line=dict(color="rgba(180,180,180,0.4)", width=1, dash="dot"), name="Topo Canal (Volatilidade)"))
            fig.add_trace(go.Scatter(x=df_trend.index, y=df_trend["Banda_Inf"], line=dict(color="rgba(180,180,180,0.4)", width=1, dash="dot"), name="Fundo Canal (Volatilidade)"))

            fig.add_hline(y=preco_alvo, line_dash="dash", line_color="#00FF7F", annotation_text=f"🎯 Alvo Líq. (+{meta_lucro_pct:.1f}%): R$ {preco_alvo:{fmt_moeda}}", annotation_position="top left")
            fig.add_hline(y=preco_medio, line_dash="solid", line_color="#FFD700", annotation_text=f"💵 Preço Médio: R$ {preco_medio:{fmt_moeda}}", annotation_position="bottom left")
            fig.add_hline(y=preco_stop, line_dash="dash", line_color="#FF4500", annotation_text=f"🛑 Stop Loss: R$ {preco_stop:{fmt_moeda}}", annotation_position="bottom left")
            fig.add_hline(y=entrada_repique, line_dash="dot", line_color="#1E90FF", annotation_text=f"🟢 Repique Entrada: R$ {entrada_repique:{fmt_moeda}}", annotation_position="bottom right")


            fig.update_layout(
                template="plotly_dark",
                height=520,
                xaxis_rangeslider_visible=False,
                margin=dict(l=10, r=10, t=30, b=10),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                yaxis_title="Preço em Reais (R$)"
            )

            st.plotly_chart(fig, use_container_width=True)
            st.caption("💡 Dica: Passe o dedo sobre as velas verdes e vermelhas para ver abertura, máxima, mínima e fechamento de cada hora.")
    except Exception:
        st.info("Não foi possível carregar o gráfico de velas neste momento.")
    st.divider()
    st.markdown("#### 4. Simulador de Recuperação & Diário de Plano de Trade")

    col_sim1, col_sim2 = st.columns(2)
        with col_sim1:
        with st.expander("🧮 Simulador: Baixar Preço Médio Agora"):
            st.write("Se o preço atual está abaixo do seu Preço Médio, veja quanto investir agora para puxar sua média para perto do preço atual:")
            novo_aporte = st.number_input("💵 Valor extra para aportar agora (R$):", min_value=0.0, value=500.0, step=50.0, format="%.2f")
            if valor_investido > 0 and preco_brl > 0:
                nova_qtd = qtd_total + (novo_aporte / preco_brl)
                novo_total = valor_investido + novo_aporte
                novo_pm = novo_total / nova_qtd
                novo_alvo_rec = novo_pm * (1 + ((meta_lucro_pct + taxa_ida_volta_pct) / 100))
                st.success(f"⚖️ **Novo Preço Médio:** R$ {novo_pm:{fmt_moeda}} (era R$ {preco_medio:{fmt_moeda}})")
                st.info(f"🎯 **Novo Alvo Líq. (+{meta_lucro_pct:.1f}%):** R$ {novo_alvo_rec:{fmt_moeda}}")
            else:
                st.warning("Preencha pelo menos a Entrada 1 lá em cima para simular.")


    with col_sim2:
        with st.expander("📋 Salvar & Baixar Plano de Trade (CSV)"):
            st.write("Salve os números desta operação para acompanhar na corretora:")
            if "historico_trades" not in st.session_state:
                st.session_state.historico_trades = []

            if st.button("💾 Salvar Plano Atual na Lista", use_container_width=True):
                st.session_state.historico_trades.append({
                    "Moeda": moeda_nome,
                    "Investido (R$)": round(valor_investido, 2),
                    "Preço Médio (R$)": round(preco_medio, 2),
                    "Alvo Final (R$)": round(preco_alvo, 2),
                    "Stop Loss (R$)": round(preco_stop, 2),
                    "Lucro Estimado (R$)": round(valor_investido * ((meta_lucro_pct - taxa_corretora_pct) / 100), 2)
                })
                st.toast("✅ Plano salvo na tabela abaixo!")

            if st.session_state.historico_trades:
                import pandas as pd
                df_trades = pd.DataFrame(st.session_state.historico_trades)
                st.dataframe(df_trades, use_container_width=True, hide_index=True)
                csv_trades = df_trades.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Baixar Planilha de Trades (.CSV)",
                    data=csv_trades,
                    file_name="plano_trade_cripto.csv",
                    mime="text/csv",
                    use_container_width=True
                )
    st.divider()
    st.subheader("📰 Termômetro de Sentimento & Notícias Cripto ao Vivo")

    col_sent, col_not = st.columns([1, 2])

    with col_sent:
        st.markdown("#### 🌡️ Medo e Ganância")
        try:
            import requests
            r_fng = requests.get("https:" + chr(47) + chr(47) + "api.alternative.me" + chr(47) + "fng" + chr(47) + "?limit=1", timeout=5).json()
            valor_fng = int(r_fng["data"][0]["value"])
            class_fng = r_fng["data"][0]["value_classification"]

            traducao_fng = {
                "Extreme Fear": "😱 Medo Extremo",
                "Fear": "😨 Medo",
                "Neutral": "😐 Neutro",
                "Greed": "🤑 Ganância",
                "Extreme Greed": "🚀 Ganância Extrema"
            }
            status_pt = traducao_fng.get(class_fng, class_fng)

            st.metric("Índice Global (0 a 100)", f"{valor_fng} / 100", status_pt)
            st.progress(valor_fng / 100)
            st.caption("Baseado na volatilidade, volume e notícias do mercado cripto.")
        except Exception:
            st.info("Termômetro indisponível no momento.")

    with col_not:
        st.markdown("#### ⚡ Últimas Manchetes (Tempo Real)")
        try:
            import xml.etree.ElementTree as ET
            url_rss = "https:" + chr(47) + chr(47) + "br.cointelegraph" + ".com" + chr(47) + "rss"
            headers_rss = {"User-Agent": "Mozilla/5.0"}
            resp_rss = requests.get(url_rss, headers=headers_rss, timeout=6)
            root = ET.fromstring(resp_rss.content)

            itens = root.findall(".//item")[:5]
            for item in itens:
                titulo = item.find("title").text
                link_not = item.find("link").text
                st.markdown(f"• [{titulo}]({link_not})")
        except Exception:
            st.info("Não foi possível carregar as manchetes agora.")



    
with aba10:
    st.subheader("⛓️ Rastreador Blockchain & Rede ao Vivo")
    st.write("Acompanhe a rede Bitcoin em tempo real sem precisar colar endereço ou consulte qualquer carteira e transação abaixo:")

    b_bc = chr(47)
    p_bc = "https:" + b_bc + b_bc

    # 1. Monitor ao vivo da rede (funciona automático sem colar nada)
    st.markdown("#### 📡 Monitor da Rede Bitcoin ao Vivo (Mempool)")
    try:
        url_taxas = p_bc + "mempool.space" + b_bc + "api" + b_bc + "v1" + b_bc + "fees" + b_bc + "recommended"
        url_mempool = p_bc + "mempool.space" + b_bc + "api" + b_bc + "mempool"
        url_altura = p_bc + "mempool.space" + b_bc + "api" + b_bc + "blocks" + b_bc + "tip" + b_bc + "height"

        r_taxas = requests.get(url_taxas, timeout=8).json()
        r_mem = requests.get(url_mempool, timeout=8).json()
        r_alt = requests.get(url_altura, timeout=8).text

        taxa_rapida = r_taxas.get("fastestFee", 0)
        taxa_media = r_taxas.get("halfHourFee", 0)
        tx_pendentes = r_mem.get("count", 0)
        custo_brl_rapido = (taxa_rapida * 140 / 100_000_000) * preco_brl

        m_bc1, m_bc2, m_bc3, m_bc4 = st.columns(4)
        m_bc1.metric("Último Bloco Minerado", f"#{int(r_alt):,}")
        m_bc2.metric("Fila de Transações", f"{tx_pendentes:,} tx")
        m_bc3.metric("Taxa Rápida (Rede)", f"{taxa_rapida} sat/vB", f"~R$ {custo_brl_rapido:,.2f}")
        m_bc4.metric("Taxa Média (30 min)", f"{taxa_media} sat/vB")
    except Exception:
        st.info("📡 Conectando aos nós da Blockchain... Use os botões abaixo para abrir os exploradores ao vivo.")

    col_exp1, col_exp2, col_exp3 = st.columns(3)
    with col_exp1:
        st.link_button("🟠 Blocos Bitcoin ao Vivo", url=p_bc + "mempool.space" + b_bc + "pt", width="stretch")
    with col_exp2:
        st.link_button("🔵 Rede Ethereum ao Vivo", url=p_bc + "etherscan.io", width="stretch")
    with col_exp3:
        st.link_button("🟣 Rede Solana ao Vivo", url=p_bc + "solscan.io", width="stretch")

    st.divider()

    # 2. Consulta específica de carteira ou transação (com exemplos prontos)
    st.markdown("#### 🔍 Consultar Carteira Específica ou Transação (Opcional)")
    rede_bc = st.selectbox("🌐 Selecione a Rede Blockchain:", [
        "Bitcoin (BTC)",
        "Ethereum / ERC-20 (ETH)",
        "Solana (SOL)",
        "BNB Smart Chain (BEP-20)"
    ])

    usar_exemplo = st.checkbox("🧪 Preencher com endereço público de exemplo (Carteira Gênesis Bitcoin)")
    valor_padrao = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa" if (usar_exemplo and rede_bc == "Bitcoin (BTC)") else ""

    endereco_ou_tx = st.text_input(
        "Cole o Endereço Público ou Hash da Transação (TXID):",
        value=valor_padrao,
        placeholder="Deixe em branco para usar o monitor ao vivo acima ou marque a caixa de exemplo"
    ).strip()

    if st.button("🔎 Consultar Carteira / Transação", type="primary"):
        if not endereco_ou_tx:
            st.warning("⚠️ Marque a caixa de exemplo acima ou cole um endereço público para consultar.")
        else:
            if rede_bc == "Bitcoin (BTC)":
                if len(endereco_ou_tx) == 64:
                    url_exp = p_bc + "mempool.space" + b_bc + "pt" + b_bc + "tx" + b_bc + endereco_ou_tx
                    st.success("✅ Transação Bitcoin identificada! Acompanhe as confirmações abaixo:")
                    st.link_button("⛓️ Ver Transação no Mempool.space", url=url_exp, width="stretch")
                else:
                    try:
                        api_btc = p_bc + "mempool.space" + b_bc + "api" + b_bc + "address" + b_bc + endereco_ou_tx
                        resp_btc = requests.get(api_btc, timeout=10)
                        if resp_btc.status_code == 200:
                            dados_btc = resp_btc.json()
                            sats_conf = dados_btc["chain_stats"]["funded_txo_sum"] - dados_btc["chain_stats"]["spent_txo_sum"]
                            sats_pend = dados_btc["mempool_stats"]["funded_txo_sum"] - dados_btc["mempool_stats"]["spent_txo_sum"]
                            saldo_btc = (sats_conf + sats_pend) / 100_000_000
                            qtd_tx = dados_btc["chain_stats"]["tx_count"] + dados_btc["mempool_stats"]["tx_count"]

                            c_b1, c_b2, c_b3 = st.columns(3)
                            c_b1.metric("Saldo na Rede (BTC)", f"{saldo_btc:.8f} BTC")
                            c_b2.metric("Valor Estimado (R$)", f"R$ {(saldo_btc * preco_brl):,.2f}")
                            c_b3.metric("Total de Transações", f"{qtd_tx}")
                        else:
                            st.error("❌ Endereço Bitcoin não encontrado.")
                    except Exception:
                        st.warning("⚠️ Use o botão abaixo para abrir o explorador completo:")

                    url_exp = p_bc + "mempool.space" + b_bc + "pt" + b_bc + "address" + b_bc + endereco_ou_tx
                    st.link_button("⛓️ Abrir Histórico Completo no Mempool.space", url=url_exp, width="stretch")

            elif rede_bc == "Ethereum / ERC-20 (ETH)":
                rota = "tx" if len(endereco_ou_tx) == 66 else "address"
                st.link_button("⛓️ Abrir no Etherscan (ETH)", url=p_bc + "etherscan.io" + b_bc + rota + b_bc + endereco_ou_tx, width="stretch")

            elif rede_bc == "Solana (SOL)":
                rota = "tx" if len(endereco_ou_tx) > 60 else "account"
                st.link_button("⛓️ Abrir no Solscan (SOL)", url=p_bc + "solscan.io" + b_bc + rota + b_bc + endereco_ou_tx, width="stretch")

            elif rede_bc == "BNB Smart Chain (BEP-20)":
                rota = "tx" if len(endereco_ou_tx) == 66 else "address"
                st.link_button("⛓️ Abrir no BscScan (BNB)", url=p_bc + "bscscan.com" + b_bc + rota + b_bc + endereco_ou_tx, width="stretch")

    st.divider()
    st.caption("🔒 Segurança: Nunca digite sua frase-semente (12/24 palavras) ou chave privada aqui.")
st.caption("Impact-Site-Verification: f698dffe-3519-49fa-a5a4-f5cf052b8c8e")
    





