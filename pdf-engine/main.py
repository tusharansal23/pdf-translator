import pymupdf
import io
import json

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from services.translation_service import translate_text
from services.pdf_translation_service import translate_pdf
from fastapi.responses import StreamingResponse
from services.pdf_generator import generate_translated_pdf
from services.language_detection_service import detect_pdf_language
from database import engine, Base
from fastapi import Depends
from auth import get_current_user
from models import User
from sqlalchemy.orm import Session
from database import get_db
from datetime import datetime, timezone
from routers.subscription_routes import router as subscription_router
from routers.paddle_routes import router as paddle_router
from fastapi.middleware.cors import CORSMiddleware

import models
from routers.auth_routes import router as auth_router

app = FastAPI(
    title="PDF Translator Engine",
    telemetry={
        "logs": False,
        "metrics": False,
        "tracing": False
    }
)
origins = [
    "https://frontend-hazel-eta-16.vercel.app",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(subscription_router)
app.include_router(paddle_router)

# Allow communication with our future React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
                "http://localhost:3000",
                "http://localhost:5173"
            ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


@app.get("/")
def home():
    return {
        "success": True,
        "message": "PDF Translator Engine is running"
    }


@app.get("/health")
def health():
    return {
        "success": True,
        "service": "PDF Engine",
        "status": "healthy"
    }


@app.post("/translate")
async def translate_pdf_text(
    text: str = Form(...),
    target_language: str = Form(...)
):
    supported_languages = [
        "hi",
        "pa",
        "fr",
        "de",
        "es",
        "ar",
        "ja",
        "zh",
        "en"
    ]

    if target_language not in supported_languages:
        raise HTTPException(
            status_code=400,
            detail="Unsupported target language"
        )

    try:
        translated = translate_text(
            text,
            target_language
        )

        return {
            "success": True,
            "original_text": text,
            "translated_text": translated,
            "target_language": target_language
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Translation failed: {str(error)}"
        )


@app.post("/detect-language")
async def detect_language(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    pdf_bytes = await file.read()

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF size must not exceed 20 MB"
        )

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    try:
        result = detect_pdf_language(pdf_bytes)

        if result is None:
            return {
                "language": "Unable to detect",
                "code": None
            }

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Language detection failed: {str(error)}"
        )

    finally:
        await file.close()



@app.post("/translate-pdf/download")
async def download_translated_pdf(
    file: UploadFile = File(...),
    target_language: str = Form(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    pdf_bytes = await file.read()

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF size must not exceed 20 MB"
        )

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    try:
        user = (
            db.query(User)
            .filter(User.id == current_user.id)
            .with_for_update()
            .first()
        )

        if not user or not user.is_active:
            raise HTTPException(
                status_code=401,
                detail="User not found or inactive"
            )

        # FREE PLAN: lifetime allowance
        if user.plan == "free":
            if user.translations_used >= user.translation_limit:
                raise HTTPException(
                    status_code=403,
                    detail={
                        "message": "You have reached your free translation limit. Upgrade your plan to continue.",
                        "plan": user.plan,
                        "translations_used": user.translations_used,
                        "translation_limit": user.translation_limit
                    }
                )

        # PAID PLANS: require an active subscription
        else:
            if user.subscription_status != "active":
                raise HTTPException(
                    status_code=403,
                    detail="Your subscription is not active. Please check your subscription."
                )

            if not user.billing_period_end:
                raise HTTPException(
                    status_code=403,
                    detail="Your subscription billing period is unavailable."
                )

            now = datetime.now(timezone.utc)

            if user.billing_period_end <= now:
                raise HTTPException(
                    status_code=403,
                    detail="Your billing period has ended. Please renew your subscription."
                )

            if user.translations_used >= user.translation_limit:
                raise HTTPException(
                    status_code=403,
                    detail={
                        "message": "You have reached your monthly translation limit.",
                        "plan": user.plan,
                        "translations_used": user.translations_used,
                        "translation_limit": user.translation_limit
                    }
                )

        # Translate PDF
        translated_blocks = translate_pdf(
            pdf_bytes,
            target_language
        )

        # Generate translated PDF
        translated_pdf = generate_translated_pdf(
            pdf_bytes,
            translated_blocks
        )

        # Deduct one translation after successful generation
        user.translations_used += 1

        db.commit()

        return StreamingResponse(
            translated_pdf,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="translated.pdf"'
            }
        )

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(error)}"
        )

    finally:
        await file.close()


@app.post("/extract")
async def extract_pdf(file: UploadFile = File(...)):

    # Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Read uploaded file
    pdf_bytes = await file.read()

    # Validate file size
    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF size must not exceed 20 MB"
        )

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    try:
        document = pymupdf.open(
            stream=io.BytesIO(pdf_bytes),
            filetype="pdf"
        )

        if document.needs_pass:
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported yet"
            )

        extracted_pages = []

        for page_number, page in enumerate(document):

            page_data = {
                "page_number": page_number + 1,
                "width": page.rect.width,
                "height": page.rect.height,
                "blocks": []
            }

            page_content = page.get_text("dict")

            for block_index, block in enumerate(page_content["blocks"]):

                # Ignore image blocks for now
                if block["type"] != 0:
                    continue

                block_data = {
                    "bbox": block["bbox"],
                    "lines": []
                }

                for line_index, line in enumerate(block["lines"]):

                    line_data = {
                        "bbox": line["bbox"],
                        "spans": []
                    }

                    for span_index, span in enumerate(line["spans"]):

                        text = span["text"]

                        if not text.strip():
                            continue

                        span_data = {
                            "id": f"{page_number}:{block_index}:{line_index}:{span_index}",
                            "text": text,
                            "bbox": span["bbox"],
                            "font": span["font"],
                            "size": span["size"],
                            "color": span["color"],
                            "flags": span["flags"]
                        }

                        line_data["spans"].append(span_data)

                    if line_data["spans"]:
                        block_data["lines"].append(line_data)

                if block_data["lines"]:
                    page_data["blocks"].append(block_data)

            extracted_pages.append(page_data)

        document.close()

        return {
            "success": True,
            "filename": file.filename,
            "total_pages": len(extracted_pages),
            "pages": extracted_pages
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Could not process PDF: {str(error)}"
        )

    finally:
        await file.close()

@app.post("/replace")
async def replace_pdf_text(
    file: UploadFile = File(...),
    replacements: str = Form(...)
):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    pdf_bytes = await file.read()

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF size must not exceed 20 MB"
        )

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    try:
        if not replacements or not replacements.strip():
            raise HTTPException(
                status_code=400,
                detail="Please provide replacement text in JSON format."
            )

        try:
            replacement_data = json.loads(replacements)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid JSON. Example: {\"0:0:0:0\": \"Translated text\"}"
            )

        if not isinstance(replacement_data, dict):
            raise ValueError("Replacements must be a JSON object")

        document = pymupdf.open(
            stream=io.BytesIO(pdf_bytes),
            filetype="pdf"
        )

        # First pass: locate original text and mark it for removal.
        pending_replacements = []

        for page_number, page in enumerate(document):
            page_content = page.get_text("dict")

            for block_index, block in enumerate(page_content["blocks"]):
                if block["type"] != 0:
                    continue

                for line_index, line in enumerate(block["lines"]):

                    for span_index, span in enumerate(line["spans"]):
                        original_text = span["text"]

                        if not original_text.strip():
                            continue

                        span_id = (
                            f"{page_number}:{block_index}:"
                            f"{line_index}:{span_index}"
                        )

                        if span_id not in replacement_data:
                            continue

                        new_text = replacement_data[span_id]

                        if not isinstance(new_text, str):
                            raise ValueError(
                                f"Replacement for {span_id} must be text"
                            )

                        if not new_text.strip():
                            continue

                        bbox = pymupdf.Rect(span["bbox"])

                        # Transparent redaction: remove the text while
                        # avoiding a white rectangle over the background.
                        page.add_redact_annot(
                            bbox,
                            fill=None,
                            cross_out=False
                        )

                        pending_replacements.append({
                            "page_number": page_number,
                            "bbox": bbox,
                            "text": new_text,
                            "font_size": span["size"],
                            "color": span["color"]
                        })

        # Second pass: apply redactions.
        # Keep images and vector graphics intact.
        for page in document:
            page.apply_redactions(
                images=0,
                graphics=0,
                text=0
            )

        # Third pass: insert replacement text.
        for item in pending_replacements:

            page = document[item["page_number"]]
            bbox = item["bbox"]
            new_text = item["text"]

            color_value = item["color"]

            color = (
                ((color_value >> 16) & 255) / 255,
                ((color_value >> 8) & 255) / 255,
                (color_value & 255) / 255
            )

            # Fit the replacement within the original text width.
            font_size = item["font_size"]
            minimum_font_size = 5

            while font_size >= minimum_font_size:

                text_width = pymupdf.get_text_length(
                    new_text,
                    fontname="helv",
                    fontsize=font_size
                )

                if text_width <= bbox.width:
                    break

                font_size -= 0.5

            if font_size < minimum_font_size:
                document.close()

                raise HTTPException(
                    status_code=422,
                    detail=(
                        "Replacement text is too long for its original "
                        f"space: {new_text[:40]}"
                    )
                )

            # Insert text approximately at its original baseline.
            page.insert_text(
                (bbox.x0, bbox.y1 - 1),
                new_text,
                fontname="helv",
                fontsize=font_size,
                color=color
            )

        output = io.BytesIO()

        document.save(output, garbage=4, deflate=True)
        document.close()

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="translated.pdf"'
            }
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"PDF replacement failed: {str(error)}"
        )

    finally:
        await file.close()