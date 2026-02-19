"""Servico de integracao com a OpenAI API para geracao de copy e sugestoes."""

import json

from openai import AsyncOpenAI

from app.config import get_settings
from app.utils.exceptions import OpenAIException
from app.utils.logger import openai_logger

settings = get_settings()

# Cliente async da OpenAI
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

# Modelos configuraveis via .env
MODEL_PRIMARY = settings.OPENAI_MODEL_PRIMARY
MODEL_MINI = settings.OPENAI_MODEL_MINI

# System prompt padrao para todas as chamadas
SYSTEM_PROMPT = """Você é um especialista sênior em performance marketing e copywriting para Meta Ads.
Mercado: Brasil (pt-BR). Moeda: R$.

Regras:
- Headlines: máx 40 caracteres
- Primary text: máx 125 chars (ideal), pode até 2200
- Descrição: máx 30 chars
- CTA sempre claro e direto
- Gatilhos mentais: urgência, escassez, prova social, curiosidade, autoridade
- Tom adaptado ao público-alvo
- SEMPRE retorne JSON válido, sem markdown"""


async def generate_variations(
    headline: str,
    primary_text: str,
    description: str,
    destination_url: str,
    call_to_action: str,
    product_description: str,
    target_audience: str,
    num_variations: int = 3,
) -> list[dict]:
    """Gera variacoes de copy para um criativo.

    Retorna lista de dicts com: headline, primary_text, description, call_to_action, approach, rationale
    """
    approaches = [
        "emocional (conexao afetiva com o publico)",
        "racional (dados, numeros e beneficios concretos)",
        "urgencia (escassez e tempo limitado)",
        "curiosidade (ganchos que geram interesse)",
        "prova social (depoimentos e resultados)",
    ]

    selected_approaches = approaches[:num_variations]

    user_prompt = f"""Gere {num_variations} variações de copy para este anúncio Meta Ads.

CRIATIVO ORIGINAL:
- Headline: {headline}
- Texto principal: {primary_text}
- Descrição: {description}
- URL destino: {destination_url}
- CTA: {call_to_action}

CONTEXTO:
- Produto/Serviço: {product_description}
- Público-alvo: {target_audience}

ABORDAGENS (uma para cada variação):
{chr(10).join(f"- Variação {i+1}: {a}" for i, a in enumerate(selected_approaches))}

Retorne um JSON com a chave "variations" contendo um array de objetos, cada um com:
- "headline": string (máx 40 chars)
- "primary_text": string (máx 125 chars ideal)
- "description": string (máx 30 chars)
- "call_to_action": string (LEARN_MORE, SHOP_NOW, SIGN_UP, BOOK_TRAVEL, CONTACT_US, DOWNLOAD, GET_OFFER)
- "approach": string (nome da abordagem usada)
- "rationale": string (explicação de por que essa variação funciona)"""

    try:
        openai_logger.info("Gerando %d variacoes de copy com %s", num_variations, MODEL_PRIMARY)
        response = await client.chat.completions.create(
            model=MODEL_PRIMARY,
            temperature=0.8,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )

        content = response.choices[0].message.content
        result = json.loads(content)
        variations = result.get("variations", [])
        openai_logger.info("Variacoes geradas com sucesso: %d", len(variations))
        return variations

    except json.JSONDecodeError as e:
        openai_logger.error("Erro ao parsear JSON da OpenAI: %s", str(e))
        raise OpenAIException(message="Resposta da OpenAI nao e um JSON valido")
    except Exception as e:
        openai_logger.error("Erro na chamada OpenAI (generate_variations): %s", str(e))
        raise OpenAIException(message=f"Erro ao gerar variacoes: {str(e)}")


async def suggest_targeting(
    product_description: str,
    current_targeting: dict | None = None,
) -> dict:
    """Sugere targeting para uma campanha.

    Retorna dict com: age_min, age_max, genders, interests, locations, rationale
    """
    current_str = ""
    if current_targeting:
        current_str = f"\n\nTARGETING ATUAL:\n{json.dumps(current_targeting, ensure_ascii=False, indent=2)}"

    user_prompt = f"""Sugira a segmentação ideal de público-alvo para este produto/serviço no Meta Ads.

PRODUTO/SERVIÇO:
{product_description}{current_str}

Retorne um JSON com:
- "age_min": número (18-65)
- "age_max": número (18-65)
- "genders": array de strings ("male", "female")
- "interests": array de strings (interesses relevantes para targeting no Meta Ads)
- "locations": array de strings (códigos de país, ex: "BR")
- "placements": array de strings (posicionamentos recomendados)
- "optimization_goal": string (objetivo de otimização recomendado)
- "rationale": string (explicação detalhada da estratégia de segmentação)"""

    try:
        openai_logger.info("Sugerindo targeting com %s", MODEL_MINI)
        response = await client.chat.completions.create(
            model=MODEL_MINI,
            temperature=0.5,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )

        content = response.choices[0].message.content
        result = json.loads(content)
        openai_logger.info("Sugestao de targeting gerada com sucesso")
        return result

    except json.JSONDecodeError as e:
        openai_logger.error("Erro ao parsear JSON da OpenAI: %s", str(e))
        raise OpenAIException(message="Resposta da OpenAI nao e um JSON valido")
    except Exception as e:
        openai_logger.error("Erro na chamada OpenAI (suggest_targeting): %s", str(e))
        raise OpenAIException(message=f"Erro ao sugerir targeting: {str(e)}")


async def analyze_performance(
    metrics_data: list[dict],
    campaign_name: str,
    campaign_objective: str,
    daily_budget: str,
) -> dict:
    """Analisa performance de uma campanha.

    Retorna dict com: diagnosis, health_score, top_issues, recommendations
    """
    metrics_str = json.dumps(metrics_data, ensure_ascii=False, indent=2, default=str)

    user_prompt = f"""Analise a performance desta campanha Meta Ads e forneça diagnóstico detalhado.

CAMPANHA:
- Nome: {campaign_name}
- Objetivo: {campaign_objective}
- Orçamento diário: R$ {daily_budget}

MÉTRICAS DIÁRIAS:
{metrics_str}

Retorne um JSON com:
- "diagnosis": string (diagnóstico geral da campanha, 2-3 parágrafos)
- "health_score": número de 0 a 100 (saúde geral da campanha)
- "top_issues": array de strings (top 3-5 problemas identificados)
- "recommendations": array de objetos, cada um com:
  - "action": string (ação recomendada)
  - "type": string (TARGETING, CREATIVE, BUDGET, BIDDING)
  - "expected_impact": string (impacto esperado: ALTO, MEDIO, BAIXO)
  - "details": string (detalhes da implementação)"""

    try:
        openai_logger.info("Analisando performance da campanha: %s", campaign_name)
        response = await client.chat.completions.create(
            model=MODEL_PRIMARY,
            temperature=0.3,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )

        content = response.choices[0].message.content
        result = json.loads(content)
        openai_logger.info(
            "Analise gerada: health_score=%s issues=%d",
            result.get("health_score"),
            len(result.get("top_issues", [])),
        )
        return result

    except json.JSONDecodeError as e:
        openai_logger.error("Erro ao parsear JSON da OpenAI: %s", str(e))
        raise OpenAIException(message="Resposta da OpenAI nao e um JSON valido")
    except Exception as e:
        openai_logger.error("Erro na chamada OpenAI (analyze_performance): %s", str(e))
        raise OpenAIException(message=f"Erro ao analisar performance: {str(e)}")
