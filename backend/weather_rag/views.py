import json
import logging

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST

from .services.retrieval_service import retrieve_relevant_chunks
from .services.gemini_tool_service import ask_climate_assistant

logger = logging.getLogger(__name__)


@csrf_protect
@require_POST
def climate_chat(request):
    try:
        body = json.loads(request.body or "{}")
        question = body.get("question", "").strip()

        if not question:
            return JsonResponse(
                {"error": "Please enter a question."},
                status=400
            )

        if len(question) > 2000:
            return JsonResponse(
                {"error": "Question must be under 2000 characters."},
                status=400
            )

        chunks = retrieve_relevant_chunks(question, top_k=4)

        rag_context_parts = []

        for item in chunks:
            title = (
                item.get("title")
                or item.get("document_title")
                or item.get("source")
                or "Climate reference"
            )

            content = (
                item.get("content")
                or item.get("chunk_text")
                or item.get("text")
                or ""
            )

            if content:
                rag_context_parts.append(
                    f"Source: {title}\n{content}"
                )

        rag_context = "\n\n".join(rag_context_parts)

        result = ask_climate_assistant(
            question=question,
            rag_context=rag_context
        )

        sources = []
        for item in chunks:
            sources.append({
                "title": (
                    item.get("title")
                    or item.get("document_title")
                    or item.get("source")
                    or "Climate reference"
                ),
                "source_type": item.get("source_type", "document"),
                "similarity": item.get("similarity")
            })

        return JsonResponse({
            "answer": result.get("answer", ""),
            "sources": sources,
            "tool_calls": result.get("tool_calls", [])
        })

    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON request."},
            status=400
        )

    except Exception:
        logger.exception("Climate assistant request failed.")
        return JsonResponse(
            {"error": "The climate assistant encountered an error. Please try again."},
            status=500
        )