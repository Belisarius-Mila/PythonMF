"""Rebuild a scan as a passive image-only PDF. No mail credentials in the renderer."""
import io
import math
import subprocess
import sys
from pathlib import Path


def clean(raw, limit):
    if not (0 < len(raw) <= limit and raw.startswith(b"%PDF-") and b"%%EOF" in raw[-1024:]):
        raise ValueError("invalid PDF")
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(Path(__file__).resolve()), str(limit)],
        cwd="/", env={"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"},
        input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=90, check=True,
    ).stdout
    if not (0 < len(result) <= limit and result.startswith(b"%PDF-") and b"%%EOF" in result[-1024:]):
        raise ValueError("invalid output")
    return result


def _lighten(bgr):
    """Estimate paper illumination between strokes. Keep dark ink and saturated colors."""
    import cv2
    import numpy as np

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    span = max(3, round(min(gray.shape) / 300)) * 2 + 1
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (span, span))
    paper = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
    paper = cv2.GaussianBlur(paper, (0, 0), sigmaX=span / 6)
    # No thresholding, erasing connected components, inpainting or cropping.
    # Ramp down the correction on dark or colored material, including stamps.
    b, g, r = cv2.split(bgr)
    chroma = cv2.max(cv2.max(b, g), r) - cv2.min(cv2.min(b, g), r)
    tone = np.arange(256, dtype=np.float32)
    lift = cv2.LUT(paper, np.clip(252 - tone, 0, 80))
    lift *= cv2.LUT(gray, np.clip((tone - 90) / 95, 0, 1))
    lift *= cv2.LUT(chroma, np.clip((48 - tone) / 32, 0, 1))
    delta = cv2.convertScaleAbs(lift)
    return cv2.add(bgr, cv2.cvtColor(delta, cv2.COLOR_GRAY2BGR))


def _render(page, scale):
    bitmap = page.render(scale=scale, may_draw_forms=False, draw_annots=False)
    try:
        return bitmap.to_numpy().copy()
    finally:
        bitmap.close()


def _rebuild(raw, limit):
    import cv2
    import pypdfium2 as pdf

    cv2.setNumThreads(1)
    checks = []
    budget = limit - 64_000
    with pdf.PdfDocument(raw) as source, pdf.PdfDocument.new() as target:
        # A scanner may embed supporting files. Never enumerate or extract them.
        # Only rendered pixels enter a new document, never objects from the source.
        if (not 1 <= len(source) <= 20 or source.get_formtype()
                or pdf.raw.FPDF_GetSecurityHandlerRevision(source) != -1
                or pdf.raw.FPDF_GetSignatureCount(source) or pdf.raw.FPDFDoc_GetJavaScriptActionCount(source)):
            raise ValueError("unsupported PDF")
        for index in range(len(source)):
            page = source[index]
            width, height = page.get_size()
            if (not 36 <= width <= 2400 or not 36 <= height <= 2400
                    or pdf.raw.FPDFPage_GetAnnotCount(page)):
                raise ValueError("unsupported page")
            pixels = 0
            for image in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]):
                pixels += math.prod(image.get_px_size())
                if pixels > 65_000_000:
                    raise ValueError("image too large")
            scale = min(240 / 72, math.sqrt(6_000_000 / (width * height)), 4000 / max(width, height))
            cleaned = _lighten(_render(page, scale))
            page.close()
            allowance = budget // (len(source) - index)
            for quality in (95, 90, 84, 78):
                ok, jpeg = cv2.imencode(".jpg", cleaned, [cv2.IMWRITE_JPEG_QUALITY, quality])
                if ok and jpeg.size <= allowance:
                    break
            if not ok or jpeg.size > budget:
                raise ValueError("output too large")
            budget -= jpeg.size
            output = target.new_page(width, height)
            image = pdf.PdfImage.new(target)
            image.load_jpeg(io.BytesIO(jpeg.tobytes()), inline=True)
            image.set_matrix(pdf.PdfMatrix().scale(width, height))
            output.insert_obj(image)
            output.gen_content()
            output.close()
            checks.append((width, height, cv2.resize(cleaned, (384, 384), interpolation=cv2.INTER_AREA)))
        stream = io.BytesIO()
        target.save(stream)
        if stream.tell() > limit:
            raise ValueError("output too large")
        result = stream.getvalue()
    # Reopen the actual PDF, checking every page in order against its cleaned raster.
    with pdf.PdfDocument(result) as saved:
        if (len(saved) != len(checks) or saved.count_attachments() or saved.get_formtype()
                or pdf.raw.FPDFDoc_GetJavaScriptActionCount(saved)):
            raise ValueError("unexpected output content")
        for index, (width, height, expected) in enumerate(checks):
            page = saved[index]
            if (page.get_size() != (width, height) or pdf.raw.FPDFPage_GetAnnotCount(page)
                    or pdf.raw.FPDFPage_CountObjects(page) != 1
                    or pdf.raw.FPDFPageObj_GetType(pdf.raw.FPDFPage_GetObject(page, 0)) != pdf.raw.FPDF_PAGEOBJ_IMAGE):
                raise ValueError("unexpected output page")
            actual = _render(page, min(2, 1024 / max(width, height)))
            page.close()
            thumb = cv2.resize(actual, (384, 384), interpolation=cv2.INTER_AREA)
            if cv2.absdiff(thumb, expected).mean() > 8:
                raise ValueError("render mismatch")
    return result


if __name__ == "__main__":
    import resource

    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    if sys.platform == "linux":
        resource.setrlimit(resource.RLIMIT_AS, (1_500_000_000, 1_500_000_000))
    maximum = int(sys.argv[1])
    sys.stdout.buffer.write(_rebuild(sys.stdin.buffer.read(maximum + 1), maximum))
