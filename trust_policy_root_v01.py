"""Root-authenticated TrustPolicy manifest verification (stdlib-only).
The pinned root fingerprint MUST be provisioned independently and protected.
"""
from __future__ import annotations
import hashlib, json
_Q=2**255-19
_L=2**252+27742317777372353535851937790883648493
_D=(-121665*pow(121666,_Q-2,_Q))%_Q
_I=pow(2,(_Q-1)//4,_Q)
class TrustRootError(ValueError): pass
def _x(y,s):
    xx=((y*y-1)*pow((_D*y*y+1)%_Q,_Q-2,_Q))%_Q
    x=pow(xx,(_Q+3)//8,_Q)
    if (x*x-xx)%_Q: x=x*_I%_Q
    if (x*x-xx)%_Q: raise TrustRootError("invalid point")
    if x==0 and s: raise TrustRootError("non-canonical point sign")
    return (_Q-x if (x&1)!=s else x)
def _decode(raw):
    if len(raw)!=32: raise TrustRootError("invalid point length")
    v=int.from_bytes(raw,"little"); s,y=v>>255,v&((1<<255)-1)
    if y>=_Q: raise TrustRootError("non-canonical point")
    return _x(y,s),y
def _add(p,q):
    x,y=p; u,v=q; z=(_D*x*u*y*v)%_Q
    return ((x*v+u*y)*pow((1+z)%_Q,_Q-2,_Q)%_Q,
            (y*v+x*u)*pow((1-z)%_Q,_Q-2,_Q)%_Q)
def _mul(p,n):
    r=(0,1)
    while n:
        if n&1:r=_add(r,p)
        p=_add(p,p); n>>=1
    return r
_by=4*pow(5,_Q-2,_Q)%_Q
_B=(_x(_by,0),_by)
def ed25519_verify(public_key,message,signature):
    if len(public_key)!=32 or len(signature)!=64:return False
    try:
        a=_decode(public_key); r=_decode(signature[:32]); s=int.from_bytes(signature[32:],"little")
        if s>=_L or a==(0,1) or r==(0,1) or _mul(a,_L)!=(0,1) or _mul(r,_L)!=(0,1):return False
        h=int.from_bytes(hashlib.sha512(signature[:32]+public_key+message).digest(),"little")%_L
        return _mul(_B,s)==_add(r,_mul(a,h))
    except (TrustRootError,ZeroDivisionError):return False
def verify_signed_trust_policy(policy,signature_hex,root_public_key_hex,pinned_root_sha256):
    try: key=bytes.fromhex(root_public_key_hex); sig=bytes.fromhex(signature_hex)
    except (TypeError,ValueError) as e: raise TrustRootError("malformed key/signature") from e
    if len(key)!=32 or len(sig)!=64:raise TrustRootError("invalid key/signature length")
    if hashlib.sha256(key).hexdigest()!=pinned_root_sha256:raise TrustRootError("root public key does not match out-of-band pin")
    try: payload=json.dumps(policy,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    except (TypeError,ValueError) as e:raise TrustRootError("policy must be canonical JSON") from e
    if not ed25519_verify(key,payload,sig):raise TrustRootError("TrustPolicy signature is invalid")
    return hashlib.sha256(payload).hexdigest()
