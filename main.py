import json
from datetime import UTC, datetime
from functools import partial
from typing import Annotated, Literal
from uuid import UUID, uuid4

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    SecretStr,
    ValidationError,
    computed_field,
    field_validator,
    model_validator,
)


def resolve_website_url(url: HttpUrl | None):
    if isinstance(url, str) and not url.startswith(("http://", "https://")):
        return HttpUrl(f"https://{url}")

    return url


class User(BaseModel):
    # Aggiungere configurazioni avanzate al model

    # strict = di default pydantic cerca di convertire i dati quando necessario
    # es "13" in 13, se non si vuole questa conversione si utilizza strict=True
    # extra = se permettere campi non attesi oppure no
    # validate_assignment = rivalida i campi dopo che vengono modificati
    # frozen = come in dataclass, non permette modifiche

    model_config = ConfigDict(
        serialize_by_alias=True,
        strict=True,
        extra="allow",
        validate_assignment=True,
        frozen=True,
    )

    # Alias permette di assegnare un nome alternativo all'attributo
    # quindi alla creazione del model sara' necessario passare l'alias
    # e non il nome dell'attributo (dopo la validazione verra
    # comunque ritornato il nome dell'attributo se serialize_by_alias non sara True)
    uid: UUID = Field(alias="id", default_factory=uuid4)

    username: Annotated[str, Field(min_length=3, max_length=20)]
    email: EmailStr

    password: SecretStr
    website_url: Annotated[
        HttpUrl | None, BeforeValidator(resolve_website_url)
    ]

    age: Annotated[int, Field(ge=13, le=130)]

    bio: str = ""
    is_active: bool = True

    first_name: str = ""
    last_name: str = ""
    follower_count: int = 0

    verified_at: datetime | None = None

    # Di default il validatore personalizzato viene eseguito
    # dopo la validazione base dichiarata all'inizio (mode="after")
    @field_validator("username", mode="after")
    @classmethod
    def validate_username(cls, v: str) -> str:
        # Una stringa alfanumerica è una sequenza di caratteri composta
        # esclusivamente da lettere (maiuscole e minuscole, dalla A alla Z) e numeri (da 0 a 9)
        if not v.replace("_", "").isalnum():
            raise ValueError(
                "Username must be alphanumeric (underscores allowed)"
            )
        return v.lower()

    # Andando a dichiarare mode="before" la validazione
    # verra eseguita prima di quella base (rimpiazzato da BeforeValidator)

    # @field_validator("website_url", mode="before")
    # @classmethod
    # def add_https(cls, v: HttpUrl | None) -> HttpUrl | None:
    #     if v and not str(v).startswith(("http://", "https://")):
    #         return HttpUrl(f"https://{v.encoded_string()}")
    #     return v

    @computed_field
    @property
    def display_name(self) -> str:
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    @computed_field
    @property
    def is_influencer(self) -> bool:
        return self.follower_count >= 10000


user = User(
    id=UUID(int=14),
    website_url=HttpUrl("https://user-website.com"),
    password=SecretStr("fewgf454yjj"),
    username="gabriele",
    email="test@gmail.com",
    age=23,
)
# Per recuperare la password non oscurata
print(user.password.get_secret_value())

# Se si riassegna un campo ad un'altro tipo Pylance da errore
# ma lato pydantic di default non viene rifatta nessuna validazione
# quindi passera qualsiasi modifica fatta
user.bio = 123

# Trasformare la classe in un dict
print(user.model_dump())

# Trasformare la classe in un json
# Escludere ed includere campi
# exclude={"password"}), include={"username", "email"}
print(user.model_dump_json(indent=2))

print(user)

try:
    user2 = User(uid=0, username=2121, email=None, age=23)
except ValidationError as e:
    print(e.json(indent=2))


# In Python, typing.Annotated è un costrutto che permette
# di associare dei metadati aggiuntivi ad un tipo di dato.
# Framework come FastAPI e Pydantic usano Annotated
# per definire regole di validazione direttamente sui parametri
# o sui campi (ad esempio limiti di lunghezza, intervalli numerici o query parameters)

# Nome è di tipo 'str', con l'aggiunta di un metadato descrittivo
name: Annotated[str, "la prima lettera è maiuscola"] = "Mario"


### Comment Model
class Comment(BaseModel):
    content: str
    author_email: EmailStr
    likes: int = 0


class BlogPost(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=200)]
    content: Annotated[str, Field(min_length=10)]
    view_count: int = 0
    is_published: bool = False
    author: User
    status: Literal["draft", "published", "archived"] = "draft"

    comments: list[Comment] = Field(default_factory=list[Comment])

    # Regex
    slug: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]

    # Field(default_factory=...) risolve il problema dei valori di default mutuabili (mutable default arguments).
    # Se usi un classico valore di default come default=[] o default={} per un attributo mutabile (come liste, dizionari o set), quel valore viene creato una sola volta quando la classe viene definita. Di conseguenza, tutte le istanze di quella classe condivideranno lo stesso identico oggetto in memoria, portando a bug difficili da scovare.
    tags: list[str] = Field(default_factory=list)

    # In questo modo la data sara' della creazione
    # della classe e non dell'instanza (sbagliato)
    # created_at: datetime = datetime.now(UTC)

    # Il modo corretto e' questo, permette l'esecuzione della funzione
    # ad ogni creazione dell'instanza. Quindi verra creato un nuovo
    # oggetto con memoria sua non condivisa con le altre instanze

    # Con lambda
    # created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))

    # Con partial (permette di bloccare (pre-impostare) uno o più argomenti di una funzione,
    #  generando una nuova funzione con un numero ridotto di parametri richiesti)
    created_at: datetime = Field(default_factory=partial(datetime.now, tz=UTC))


### BlogPost Dictionary
post_data = {
    "title": "Understanding Pydantic Models",
    "content": "Pydantic makes data validation easy and intuitive...",
    "slug": "understanding-pydantic",
    "author": {
        "username": "coreyms",
        "email": "CoreyMSchafer@gmail.com",
        "age": 39,
        "password": "secret123",
    },
    "comments": [
        {
            "content": "I think I understand nested models now!",
            "author_email": "student@example.com",
            "likes": 25,
        },
        {
            "content": "Can you cover FastAPI next?",
            "author_email": "viewer@example.com",
            "likes": 15,
        },
    ],
}

post = BlogPost(**post_data)

print(post.model_dump_json(indent=2))


class UserRegistration(BaseModel):
    email: EmailStr
    password: SecretStr
    confirm_password: SecretStr

    @model_validator(mode="after")
    def passwords_match(self) -> "UserRegistration":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        # RITORNARE SEMPRE L'INSTANZA
        return self


UserRegistration(
    email="test@gmail.com",
    password=SecretStr("test"),
    confirm_password=SecretStr("test"),
)

user_data = {
    "id": "3bc4bf25-1b73-44da-9078-f2bb310c7374",
    "username": "Corey_Schafer",
    "email": "CoreyMSchafer@gmail.com",
    "age": 39,
    "password": "secret123",
    "notes": "Kind've a Karen...",
}
user = User.model_validate_json(json.dumps(user_data))

user.email = "CoreyMSchafer2@gmail.com"

print(user.model_dump_json(indent=2))
