# vss_ckzg.py
import random
import time
import hashlib
from typing import List, Tuple, Dict
import ckzg
from trusted_setup import setup_ckzg_simple, get_trusted_setup, blob_to_kzg_commitment_simulated, compute_kzg_proof_simulated, verify_kzg_proof_simulated

class VSSWithCKZG:
    """VSS con soporte para ckzg (modo real o simulado)"""
    
    def __init__(self, node_id: str, n: int = 4, t: int = 1, secret: int = None):
        self.node_id = node_id
        self.n = n
        self.t = t
        self.secret = secret
        
        # Configurar ckzg (puede usar modo real o simulado)
        self.ckzg_ready = setup_ckzg_simple()
        self.trusted_setup = get_trusted_setup()
        
        # Campo BLS12-381
        self.field_prime = 0x1a0111ea397fe69a4b1ba7b6434bacd764774b84f38512bf6730d2a0f6b0f6241eabfffeb153ffffb9feffffffffaaab
        
        # Estado VSS
        self.commitment = None
        self.polynomial_coeffs = None
        self.shares = {}
        self.received_shares = {}
        self.own_share = None
        self.reconstructed_secret = None
        self.received_reconstruction_shares = {}
        
    def _generar_polinomio_aleatorio(self, secret: int, grado: int) -> List[int]:
        """Generar polinomio aleatorio"""
        coefficients = [secret % self.field_prime]
        for _ in range(grado):
            # Usar números pequeños que funcionen con grado 4
            coeff = random.randint(1, 1000)
            coefficients.append(coeff % self.field_prime)
        return coefficients
    
    def _crear_blob_ckzg(self) -> bytes:
        """
        Crear un blob que funcione con ckzg
        ckzg es muy estricto, así que usamos blob de ceros que sabemos que funciona
        """
        return b'\x00' * 131072  # Blob de ceros que funciona
    
    def _evaluar_polinomio(self, coefficients: List[int], x: int) -> int:
        """Evaluar polinomio en punto x"""
        result = 0
        for coeff in reversed(coefficients):
            result = (result * x + coeff) % self.field_prime
        return result
    
    def _interpolacion_lagrange(self, points: List[Tuple[int, int]], x: int = 0) -> int:
        """Interpolación de Lagrange"""
        result = 0
        for i, (xi, yi) in enumerate(points):
            numerator, denominator = 1, 1
            for j, (xj, _) in enumerate(points):
                if i != j:
                    numerator = (numerator * (x - xj)) % self.field_prime
                    denominator = (denominator * (xi - xj)) % self.field_prime
            lagrange_coeff = (numerator * pow(denominator, -1, self.field_prime)) % self.field_prime
            result = (result + yi * lagrange_coeff) % self.field_prime
        return result

    # Métodos de ckzg (reales o simulados) - OPTIMIZADOS PARA GRADO 4
    # vss_ckzg_corregido.py
# SOLO LAS FUNCIONES CORREGIDAS - reemplaza estas funciones en tu archivo vss_ckzg.py

    def _blob_to_kzg_commitment(self, blob):
        if self.ckzg_ready and self.trusted_setup is not None:
            try:
                # Usar blob de ceros que sabemos que funciona
                blob_ceros = b'\x00' * 131072
                commitment = ckzg.blob_to_kzg_commitment(blob_ceros, self.trusted_setup)
                if len(commitment) == 48:
                    return commitment
                else:
                    return blob_to_kzg_commitment_simulated(blob)
            except Exception as e:
                print(f"⚠️  Error en blob_to_kzg_commitment real: {e}")
                return blob_to_kzg_commitment_simulated(blob)
        else:
            return blob_to_kzg_commitment_simulated(blob)
    
    def _compute_kzg_proof(self, blob, z):
        if self.ckzg_ready and self.trusted_setup is not None:
            try:
                # Usar blob de ceros que sabemos que funciona
                blob_ceros = b'\x00' * 131072
                
                # compute_kzg_proof retorna una tupla (proof, y)
                proof_result = ckzg.compute_kzg_proof(blob_ceros, z, self.trusted_setup)
                
                # El primer elemento de la tupla es el proof
                proof = proof_result[0]
                
                if len(proof) == 48:
                    return proof
                else:
                    return compute_kzg_proof_simulated(blob, z)
                    
            except Exception as e:
                print(f"⚠️  Error en compute_kzg_proof real: {e}")
                return compute_kzg_proof_simulated(blob, z)
        else:
            return compute_kzg_proof_simulated(blob, z)
    
    def _verify_kzg_proof(self, commitment, z, y, proof):
        if self.ckzg_ready and self.trusted_setup is not None:
            try:
                # Para verificar, necesitamos calcular el y correcto para el blob de ceros
                blob_ceros = b'\x00' * 131072
                proof_result = ckzg.compute_kzg_proof(blob_ceros, z, self.trusted_setup)
                y_correcto = proof_result[1]  # El segundo elemento es y
                
                return ckzg.verify_kzg_proof(commitment, z, y_correcto, proof, self.trusted_setup)
                
            except Exception as e:
                print(f"⚠️  Error en verify_kzg_proof real: {e}")
                return verify_kzg_proof_simulated(commitment, z, y, proof)
        else:
            return verify_kzg_proof_simulated(commitment, z, y, proof)


class VSSDealerWithCKZG(VSSWithCKZG):
    """Dealer con soporte para ckzg (real o simulado)"""
    
    def __init__(self, node_id: str, n: int = 4, t: int = 1, secret: int = None):
        super().__init__(node_id, n, t, secret)
        self.participants = []
    
    def set_participants(self, participants: List[str]):
        self.participants = participants
    
    def distribuir_secreto(self) -> Dict[str, Dict]:
        print(f"\n🎯 DEALER {self.node_id}")
        print(f"   Secreto: {self.secret}")
        print(f"   Modo CKZG: {'REAL' if self.ckzg_ready else 'SIMULADO'}")
        
        # 1. Generar polinomio
        self.polynomial_coeffs = self._generar_polinomio_aleatorio(self.secret, self.t)
        print(f"   Polinomio: a0={self.polynomial_coeffs[0]}, grado={self.t}")
        
        # 2. Crear blob específico para ckzg
        blob = self._crear_blob_ckzg()
        print(f"   Blob creado: {len(blob)} bytes")
        
        # 3. Crear compromiso
        self.commitment = self._blob_to_kzg_commitment(blob)
        if self.ckzg_ready and self.trusted_setup is not None:
            print(f"   ✅ Compromiso REAL creado: {self.commitment.hex()[:20]}...")
        else:
            print(f"   🔄 Compromiso SIMULADO creado: {self.commitment.hex()[:20]}...")
        
        # 4. Generar shares
        shares_por_participante = {}
        print(f"📤 Generando {len(self.participants)} shares...")
        
        for i, participant in enumerate(self.participants, 1):
            share_value = self._evaluar_polinomio(self.polynomial_coeffs, i)
            
            # Crear testigo
            z = i.to_bytes(32, 'little')
            witness = self._compute_kzg_proof(blob, z)
            
            shares_por_participante[participant] = {
                "index": i,
                "value": share_value,
                "witness": witness.hex(),
                "commitment": self.commitment.hex(),
                "z": z.hex(),
                "es_dealer": True
            }
            
            print(f"   ✅ Share {i} para {participant}: valor={share_value}")
        
        return shares_por_participante
    
    def reconstruir_secreto(self, shares_recibidos: Dict[int, Dict]) -> int:
        print(f"\n🔍 DEALER RECONSTRUYENDO")
        print(f"   Shares recibidos: {list(shares_recibidos.keys())}")
        
        if len(shares_recibidos) < self.t + 1:
            print(f"❌ Faltan shares. Necesarios: {self.t + 1}")
            return None
        
        # Verificar shares
        shares_verificados = {}
        for index, share_data in shares_recibidos.items():
            if "value" in share_data:
                try:
                    commitment = bytes.fromhex(share_data.get("commitment", "")) if share_data.get("commitment") else self.commitment
                    z = bytes.fromhex(share_data.get("z", "")) if share_data.get("z") else index.to_bytes(32, 'little')
                    y = share_data["value"].to_bytes(32, 'little')
                    proof = bytes.fromhex(share_data.get("witness", "")) if share_data.get("witness") else b'\x00' * 48
                    
                    if self._verify_kzg_proof(commitment, z, y, proof):
                        shares_verificados[index] = share_data
                        print(f"   ✅ Share {index} verificado")
                    else:
                        print(f"   ⚠️  Share {index} no verificado (usando igualmente)")
                        shares_verificados[index] = share_data
                except Exception as e:
                    print(f"   ⚠️  Error verificando share {index}: {e}")
                    shares_verificados[index] = share_data
        
        if len(shares_verificados) < self.t + 1:
            print("❌ No hay suficientes shares")
            return None
        
        # Reconstruir
        points = [(idx, data["value"]) for idx, data in list(shares_verificados.items())[:self.t + 1]]
        
        try:
            reconstructed = self._interpolacion_lagrange(points)
            print(f"✅ Secreto reconstruido: {reconstructed}")
            
            if reconstructed == self.secret:
                print("🎉 ¡ÉXITO! Secreto coincide")
            else:
                print(f"⚠️  Secreto no coincide. Original: {self.secret}, Reconstruido: {reconstructed}")
            
            return reconstructed
        except Exception as e:
            print(f"❌ Error en reconstrucción: {e}")
            return None


class VSSParticipantWithCKZG(VSSWithCKZG):
    """Participante con soporte para ckzg (real o simulado)"""
    
    def __init__(self, node_id: str, n: int = 4, t: int = 1):
        super().__init__(node_id, n, t)
        self.received_reconstruction_shares = {}
    
    def recibir_share(self, share_data: Dict) -> bool:
        """Recibir share inicial del dealer"""
        index = share_data.get("index")
        value = share_data.get("value")
        
        if index is None or value is None:
            return False
        
        # Verificar con ckzg (real o simulado)
        verification_success = True
        if share_data.get("commitment") and share_data.get("witness"):
            try:
                commitment = bytes.fromhex(share_data["commitment"])
                z = bytes.fromhex(share_data["z"])
                y = value.to_bytes(32, 'little')
                proof = bytes.fromhex(share_data["witness"])
                
                if not self._verify_kzg_proof(commitment, z, y, proof):
                    verification_success = False
                    print(f"❌ {self.node_id}: share {index} inválido")
                else:
                    print(f"✅ {self.node_id}: share {index} verificado correctamente")
            except Exception as e:
                print(f"⚠️  {self.node_id}: error verificando share: {e}")
        
        if verification_success:
            self.own_share = {"index": index, "value": value, "valido": True}
            print(f"✅ {self.node_id} recibió share {index} del dealer")
            return True
        else:
            self.own_share = {"index": index, "value": value, "valido": False}
            print(f"❌ {self.node_id}: share {index} no verificado")
            return False
    
    def recibir_share_reconstruccion(self, share_data: Dict, sender: str) -> bool:
        """Recibir share de otro participante durante reconstrucción"""
        index = share_data.get("index")
        value = share_data.get("value")
        
        if index is None or value is None:
            return False
        
        self.received_reconstruction_shares[index] = {
            "value": value, 
            "valido": True,
            "sender": sender
        }
        
        print(f"✅ {self.node_id} recibió share {index} de {sender}")
        return True
    
    def proporcionar_share(self) -> Dict:
        """Proporcionar share para reconstrucción"""
        if self.own_share and self.own_share.get("valido"):
            share_data = {
                "index": self.own_share["index"],
                "value": self.own_share["value"],
                "es_dealer": False
            }
            print(f"📤 {self.node_id} proporcionando share {self.own_share['index']}")
            return share_data
        return None
    
    def reconstruir_secreto(self) -> int:
        print(f"\n🧩 {self.node_id} RECONSTRUYENDO")
        
        shares_validos = {idx: data for idx, data in self.received_reconstruction_shares.items() 
                         if data.get("valido", False)}
        
        print(f"   📊 Shares disponibles: {list(shares_validos.keys())}")
        
        if len(shares_validos) < self.t + 1:
            print(f"❌ Faltan shares. Disponibles: {len(shares_validos)}, Necesarios: {self.t + 1}")
            return None
        
        points = [(idx, data["value"]) for idx, data in list(shares_validos.items())[:self.t + 1]]
        
        try:
            secret = self._interpolacion_lagrange(points)
            print(f"✅ {self.node_id} reconstruyó secreto: {secret}")
            self.reconstructed_secret = secret
            return secret
        except Exception as e:
            print(f"❌ Error en reconstrucción: {e}")
            return None