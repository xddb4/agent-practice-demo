"""Account-scoped document metadata and chunks; no external index or embedding."""
from fastapi import HTTPException
from sqlalchemy import select, delete, func

from ..core.db import Record
from .files import FileRepository


class MaterialDocumentRepository:
    def __init__(self, db, owner):
        self.db, self.owner = db, owner

    def save(self, metadata, chunks):
        key = metadata['id']
        self.db.add(Record(id='material:' + key, owner=self.owner,
                           kind='material-document', data=metadata))
        for chunk in chunks:
            self.db.add(Record(id=f"material-chunk:{key}:{chunk['index']:06d}",
                               owner=self.owner, kind='material-chunk',
                               data={'file_id': key, **chunk}))

    def query(self, kind):
        return select(Record).where(Record.owner == self.owner, Record.kind == kind)

    def list(self, offset, limit):
        query = self.query('material-document')
        total = self.db.scalar(select(func.count()).select_from(query.subquery()))
        rows = self.db.scalars(query.order_by(Record.data['created_at'].as_string().desc(), Record.id)
                               .offset(offset).limit(limit)).all()
        return {'items': [row.data for row in rows], 'total': total}

    def get(self, key):
        FileRepository(self.db, self.owner).get(key)
        row = self.db.get(Record, 'material:' + str(key))
        if not row or row.owner != self.owner or row.kind != 'material-document':
            raise HTTPException(404, '资料尚未入库，请重新上传历史附件')
        return row

    def chunk_query(self, key):
        return self.query('material-chunk').where(Record.data['file_id'].as_string() == str(key))

    def chunks(self, key, offset, limit):
        metadata = self.get(key).data
        rows = self.db.scalars(self.chunk_query(key).order_by(Record.id)
                               .offset(offset).limit(limit)).all()
        return {'document': metadata, 'items': [row.data for row in rows],
                'total': metadata['chunk_count'], 'offset': offset}

    def remove(self, key):
        document = self.get(key)
        chunk_ids = self.chunk_query(key).with_only_columns(Record.id)
        self.db.execute(delete(Record).where(Record.id.in_(chunk_ids)))
        self.db.delete(document)
        self.db.delete(FileRepository(self.db, self.owner).get(key))
