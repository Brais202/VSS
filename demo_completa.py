# demo_completa.py
from vss_ckzg import VSSDealerWithCKZG, VSSParticipantWithCKZG

def main():
    print("=== DEMO VSS COMPLETA ===")
    print("🔧 Modo: CKZG automático (real o simulado)\n")
    
    # Configuración
    SECRETO = 123
    N, T = 5, 2  # 5 participantes, necesita 3 para reconstruir
    
    print(f"📋 Configuración:")
    print(f"   - Secreto: {SECRETO}")
    print(f"   - Participantes (n): {N}")
    print(f"   - Umbral (t): {T}")
    print(f"   - Shares necesarios para reconstruir: {T + 1}\n")
    
    # Crear sistema
    dealer = VSSDealerWithCKZG("dealer", n=N, t=T, secret=SECRETO)
    participants = ["p1", "p2", "p3", "p4"]
    dealer.set_participants(participants)
    
    # Crear participantes
    participantes_obj = {}
    for pid in participants:
        participantes_obj[pid] = VSSParticipantWithCKZG(pid, n=N, t=T)
    
    print("✅ Sistema VSS inicializado\n")
    
    # Fase 1: Distribución
    print("=" * 50)
    print("📦 FASE 1: DISTRIBUCIÓN DEL SECRETO")
    print("=" * 50)
    
    shares = dealer.distribuir_secreto()
    
    for pid, participant in participantes_obj.items():
        if pid in shares:
            success = participant.recibir_share(shares[pid])
            print(f"   {'✅' if success else '❌'} {pid} recibió share")
    
    # Fase 2: Reconstrucción
    print("\n" + "=" * 50)
    print("🔧 FASE 2: RECONSTRUCCIÓN DEL SECRETO")
    print("=" * 50)
    
    # Compartir shares entre participantes
    print("\n🔄 Compartiendo shares entre participantes...")
    shares_compartidos = {}
    for pid, participant in participantes_obj.items():
        share_data = participant.proporcionar_share()
        if share_data:
            shares_compartidos[pid] = share_data
            print(f"   📤 {pid} → share {share_data['index']}")
    
    # Distribuir shares
    for source_pid, share_data in shares_compartidos.items():
        for target_pid, target_participant in participantes_obj.items():
            if source_pid != target_pid:
                target_participant.recibir_share_reconstruccion(share_data, source_pid)
    
    # Reconstruir secreto
    print("\n🎯 RECONSTRUYENDO SECRETO...")
    
    # Dealer reconstruye
    print("\n--- Dealer ---")
    shares_para_dealer = {data["index"]: data for data in shares_compartidos.values()}
    resultado_dealer = dealer.reconstruir_secreto(shares_para_dealer)
    
    # Participantes reconstruyen
    print("\n--- Participantes ---")
    resultados = {}
    for pid, participant in participantes_obj.items():
        resultado = participant.reconstruir_secreto()
        resultados[pid] = resultado
    
    # Verificar resultados
    print("\n" + "=" * 50)
    print("📊 RESULTADOS FINALES")
    print("=" * 50)
    
    exito_dealer = resultado_dealer == SECRETO
    exito_participantes = all(r == SECRETO for r in resultados.values())
    
    print(f"🔐 Secreto original: {SECRETO}")
    print(f"🎯 Dealer reconstruyó: {resultado_dealer} {'✅' if exito_dealer else '❌'}")
    
    for pid, resultado in resultados.items():
        correcto = resultado == SECRETO
        print(f"🎯 {pid} reconstruyó: {resultado} {'✅' if correcto else '❌'}")
    
    if exito_dealer and exito_participantes:
        print(f"\n🎉 ¡ÉXITO TOTAL! Todos reconstruyeron el secreto correctamente")
    else:
        print(f"\n⚠️  Reconstrucción parcial. Revisar configuración.")
    
    print("\n" + "=" * 50)
    print("🏁 DEMO COMPLETADA")
    print("=" * 50)

if __name__ == "__main__":
    main()