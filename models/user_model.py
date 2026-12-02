from sqlalchemy.exc import IntegrityError
from models.db_helpers import fetch_records,insert_record

def get_user_by_email(email):
  normalized_email = (email or "").strip().lower()
  if not normalized_email:
    return None
  query="SELECT * FROM users WHERE LOWER(TRIM(email))= :email"
  rows= fetch_records(query,{"email": normalized_email})
  if not rows:
    return None
  row=rows[0]
  if isinstance(row,dict):
    return row
  if hasattr(row,"_mapping"):
    return dict(row._mapping)
  return dict(row)

def create_customer(name,email,password,phone_number):
  normalized_email = (email or "").strip().lower()
  if get_user_by_email(normalized_email):
    return None
  query="""
  INSERT INTO users(name,email,password,phone_number,role)
  VALUES (:name,:email,:password,:phone_number,'Customer')
  """
  return insert_record(
    query,
    {
    "name": name.strip(),
    "email": normalized_email,
    "password": password,
    "phone_number": phone_number.strip(),
    },
  )
def authenticate_user(email,password):
  user=get_user_by_email(email)
  if not user:
    return None
  stored_password=user.get("password")
  if stored_password !=password:
    return None
  return {
    "id":user.get("id"),
    "name":user.get("name"),
    "email":user.get("email"),
    "role":user.get("role"),
  }