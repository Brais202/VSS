# trusted_setup.py
import ckzg
import hashlib
import os

# Variable global para guardar el trusted setup
_trusted_setup = None
_loaded = False

def setup_ckzg_real():
    """
    Configuración real de ckzg con grado 4
    """
    global _trusted_setup, _loaded
    if _loaded:
        return _trusted_setup is not None

    try:
        print("🔧 Configurando ckzg con trusted setup real...")
        
        setup_file = "trusted_setup.txt"
        
        if not os.path.exists(setup_file):
            print(f"❌ Archivo {setup_file} no encontrado")
            print("⚠️  Usando modo simulado")
            return False
        
        print(f"📁 Usando archivo: {setup_file}")
        
        # ¡USAR GRADO 4 QUE SABEMOS QUE FUNCIONA!
        _trusted_setup = ckzg.load_trusted_setup("trusted_setup.txt", 4)
        _loaded = True
        
        print("✅ ckzg configurado con trusted setup real (grado 4)")
        return True
        
    except Exception as e:
        print(f"⚠️ Error configurando ckzg: {e}")
        print("🔄 Usando modo simulado")
        return False

def setup_ckzg_simple():
    """
    Configuración simple de ckzg
    """
    return setup_ckzg_real()

def get_trusted_setup():
    """
    Obtener el objeto trusted_setup (PyCapsule)
    """
    return _trusted_setup

# Funciones simuladas para cuando ckzg no está disponible
def blob_to_kzg_commitment_simulated(blob):
    """Simulación de blob_to_kzg_commitment"""
    return hashlib.sha256(blob).digest()[:48]  # 48 bytes como el real

def compute_kzg_proof_simulated(blob, z):
    """Simulación de compute_kzg_proof"""
    return hashlib.sha256(blob + z).digest()[:48]  # 48 bytes como el real

def verify_kzg_proof_simulated(commitment, z, y, proof):
    """Simulación de verify_kzg_proof - siempre True para testing"""
    return True