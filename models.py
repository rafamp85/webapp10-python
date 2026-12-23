from database import db
from flask_login import UserMixin

class Task(db.Model):
    id: db.Mapped[int] = db.mapped_column(primary_key=True)

    task: db.Mapped[str] = db.mapped_column(
        db.String(100),
        nullable=False
    )

    completed: db.Mapped[bool] = db.mapped_column(default=False)

    user_id: db.Mapped[int] = db.mapped_column(db.ForeignKey('user.id'))


class User(UserMixin, db.Model):
    id: db.Mapped[int] = db.mapped_column(primary_key=True)

    username: db.Mapped[str] = db.mapped_column(
        db.String(200),
        unique=True,
        nullable=False
    )

    email: db.Mapped[str] = db.mapped_column(
        db.String(200),
        nullable=False
    )

    password: db.Mapped[str] = db.mapped_column(
        db.String(200),
        nullable=False
    )