import json, os
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from .models import Review

API_TOKEN = os.getenv("GUESTBOOK_TOKEN")

def _require_api_key(request):
    if API_TOKEN:
        token = request.headers.get("X-API-Key")
        if token != API_TOKEN:
            return JsonResponse({"detail": "Unauthorized"}, status=401)

@csrf_exempt
def reviews_handler(request):
    if request.method == "GET":
        data = [
            {"id": r.id, "author": r.author, "text": r.text, "created_at": r.created_at.isoformat()}
            for r in Review.objects.all()
        ]
        return JsonResponse(data, safe=False)

    if request.method == "POST":
        unauthorized = _require_api_key(request)
        if unauthorized:
            return unauthorized

        try:
            payload = json.loads(request.body.decode("utf-8"))
            author = payload.get("author", "").strip()
            text = payload.get("text", "").strip()
            if not author or not text:
                return HttpResponseBadRequest("author and text are required")
        except Exception:
            return HttpResponseBadRequest("invalid json")

        r = Review.objects.create(author=author, text=text)
        return JsonResponse(
            {"id": r.id, "author": r.author, "text": r.text, "created_at": r.created_at.isoformat()},
            status=201,
        )

    return HttpResponseNotAllowed(["GET", "POST"])
