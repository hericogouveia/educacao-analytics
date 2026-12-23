async function carregarIndicadores() {

    try {

        const resposta = await fetch("/api/indicadores");

        if (!resposta.ok) {
            throw new Error("Falha ao consultar a API");
        }

        const dados = await resposta.json();

        const formatarNumero = new Intl.NumberFormat("pt-BR");

        document.getElementById("total-avaliacoes").textContent =
            formatarNumero.format(dados.total_avaliacoes);

        document.getElementById("respostas-validas").textContent =
            formatarNumero.format(dados.respostas_validas);

        document.getElementById("respostas-positivas").textContent =
            formatarNumero.format(dados.respostas_positivas);

        document.getElementById("csat").textContent =
            dados.csat === null
                ? "--"
                : dados.csat.toFixed(2).replace(".", ",") + "%";

    } catch (erro) {

        console.error("Erro:", erro);

        const aviso = document.createElement("p");
        aviso.textContent = "Não foi possível carregar os indicadores.";
        aviso.setAttribute("role", "alert");

        document.querySelector("main").prepend(aviso);
    }
}

carregarIndicadores();

async function carregarRanking(endpoint, containerId, campoNome) {

    const container = document.getElementById(containerId);

    try {

        const resposta = await fetch(endpoint);

        if (!resposta.ok) {
            throw new Error("Falha ao carregar ranking");
        }

        const dados = await resposta.json();

        container.replaceChildren();

        dados.forEach(item => {

            const linha = document.createElement("div");
            linha.className = "ranking-item";

            const rotulo = document.createElement("div");
            rotulo.className = "ranking-rotulo";

            const nome = document.createElement("span");
            nome.textContent = item[campoNome] +
                (item.ativo === false ? " (Inativo)" : "");

            const valor = document.createElement("strong");
            valor.textContent = item.csat === null
                ? "--"
                : item.csat.toFixed(2).replace(".", ",") + "%";

            const trilho = document.createElement("div");
            trilho.className = "ranking-trilho";

            const barra = document.createElement("div");
            barra.className = "ranking-barra";
            barra.style.width =
                Math.max(0, Math.min(100, item.csat ?? 0)) + "%";

            rotulo.append(nome, valor);
            trilho.append(barra);
            linha.append(rotulo, trilho);
            container.append(linha);
        });

    } catch (erro) {

        console.error(erro);
        container.textContent = "Não foi possível carregar o ranking.";
    }
}

carregarRanking(
    "/api/professores",
    "ranking-professores",
    "nome_professor"
);

carregarRanking(
    "/api/turmas",
    "ranking-turmas",
    "nome_turma"
);

async function carregarDistribuicao() {

    const container = document.getElementById("distribuicao");

    try {

        const resposta = await fetch("/api/distribuicao");

        if (!resposta.ok) {
            throw new Error("Falha ao carregar distribuição");
        }

        const dados = await resposta.json();

        const maiorQuantidade = Math.max(
            1, ...dados.map(item => item.quantidade)
        );

        container.replaceChildren();

        dados.forEach(item => {

            const coluna = document.createElement("div");
            coluna.className = "coluna-nota";

            const valor = document.createElement("strong");
            valor.textContent = item.quantidade;

            const area = document.createElement("div");
            area.className = "area-barra";

            const barra = document.createElement("div");
            barra.className = item.nota >= 4
                ? "barra-nota positiva"
                : "barra-nota";

            barra.style.height =
                (item.quantidade / maiorQuantidade * 100) + "%";

            const rotulo = document.createElement("span");
            rotulo.textContent = "Nota " + item.nota;

            area.append(barra);
            coluna.append(valor, area, rotulo);
            container.append(coluna);
        });

    } catch (erro) {

        console.error(erro);
        container.textContent = "Erro ao carregar distribuição.";
    }
}

carregarDistribuicao();

async function carregarEvolucao() {

    try {

        const resposta = await fetch("/api/evolucao");

        if (!resposta.ok) {
            throw new Error("Falha ao carregar evolução");
        }

        const dados = (await resposta.json())
            .filter(item => item.csat !== null);

        const canvas = document.getElementById("grafico-evolucao");
        const ctx = canvas.getContext("2d");

        ctx.clearRect(0, 0, canvas.width, canvas.height);

        const esquerda = 50;
        const direita = canvas.width - 50;
        const topo = 30;
        const base = canvas.height - 40;

        const escalaY = valor =>
            base - (valor / 100) * (base - topo);

        ctx.font = "12px Segoe UI";
        ctx.textAlign = "right";

        // Linhas de referência
        for (let valor = 0; valor <= 100; valor += 25) {

            const y = escalaY(valor);

            ctx.strokeStyle = "#e5eaf0";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(esquerda, y);
            ctx.lineTo(direita, y);
            ctx.stroke();

            ctx.fillStyle = "#64748b";
            ctx.fillText(valor + "%", esquerda - 8, y + 4);
        }

        // Coordenadas dos pontos
        const pontos = dados.map((item, i) => ({
            x: esquerda + (dados.length === 1
                ? (direita - esquerda) / 2
                : i * (direita - esquerda) / (dados.length - 1)),
            y: escalaY(item.csat),
            csat: item.csat,
            mes: item.mes
        }));

        // Linha
        ctx.strokeStyle = "#0b3c6f";
        ctx.lineWidth = 3;
        ctx.beginPath();

        pontos.forEach((p, i) => {
            if (i === 0) ctx.moveTo(p.x, p.y);
            else ctx.lineTo(p.x, p.y);
        });

        ctx.stroke();

        // Marcadores e rótulos
        pontos.forEach(p => {

            ctx.fillStyle = "#0b3c6f";
            ctx.beginPath();
            ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
            ctx.fill();

            ctx.textAlign = "center";
            ctx.fillText(
                p.csat.toFixed(2).replace(".", ",") + "%",
                p.x, p.y - 12
            );

            const mes = p.mes.substring(5, 7)
                + "/" + p.mes.substring(0, 4);

            ctx.fillStyle = "#64748b";
            ctx.fillText(mes, p.x, base + 22);
        });

    } catch (erro) {
        console.error("Erro ao carregar evolução:", erro);
    }
}

carregarEvolucao();