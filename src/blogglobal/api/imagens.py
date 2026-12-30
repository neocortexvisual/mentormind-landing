from io import BytesIO
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Response, UploadFile
from PIL import Image, UnidentifiedImageError

from .auth import require_origin, require_user
from .db import connect

router = APIRouter(prefix='/api/imagens')
Image.MAX_IMAGE_PIXELS = 20_000_000


@router.post('', status_code=201, dependencies=[Depends(require_origin), Depends(require_user)])
def upload(file: UploadFile):
    data = file.file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(413, 'A imagem deve ter no máximo 5 MB.')
    try:
        with Image.open(BytesIO(data)) as image:
            if image.width * image.height > 20_000_000:
                raise ValueError()
            mime = {'JPEG': 'image/jpeg', 'PNG': 'image/png', 'WEBP': 'image/webp', 'GIF': 'image/gif', 'AVIF': 'image/avif'}.get(image.format)
            image.verify()
        if not mime:
            raise ValueError()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(422, 'Imagem inválida ou muito grande em pixels.')
    image_id = uuid4()
    with connect() as db:
        db.execute('INSERT INTO blog_images(id,content_type,data) VALUES(%s,%s,%s)', (image_id, mime, data))
    return {'url': f'/api/imagens/{image_id}'}


@router.get('/{image_id}')
def image(image_id: UUID):
    with connect() as db:
        row = db.execute('SELECT content_type,data FROM blog_images WHERE id=%s', (image_id,)).fetchone()
    if not row:
        raise HTTPException(404, 'Imagem não encontrada.')
    return Response(bytes(row['data']), media_type=row['content_type'], headers={'X-Content-Type-Options': 'nosniff', 'Cache-Control': 'public, max-age=31536000, immutable'})
