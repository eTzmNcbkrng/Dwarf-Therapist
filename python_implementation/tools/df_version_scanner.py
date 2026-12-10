#!/usr/bin/env python3
"""
DF Version Scanner - Detecta versão e checksum do Dwarf Fortress em execução
Para usar na criação de novos memory layouts para Dwarf Therapist
"""

import struct
import psutil
import hashlib
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from process_memory import (IS_LINUX, ProcessMemory, executable_md5,
                            find_df_pid, platform_layout_dir)

PLATFORM_TAG = "linux64" if IS_LINUX else "win64"

def find_df_process():
    """Encontra o processo do Dwarf Fortress"""
    df_names = ['dwarf fortress', 'dwarfort', 'dwarffortress']
    
    for proc in psutil.process_iter(['pid', 'name', 'exe']):
        try:
            proc_name = proc.info['name'].lower()
            if any(df_name in proc_name for df_name in df_names):
                return {
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'exe': proc.info['exe']
                }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None

def calculate_checksum(exe_path, pid):
    """Checksum como o DT usa: timestamp PE (Windows) ou MD5[:4] do executável (Linux)"""
    if IS_LINUX:
        md5 = executable_md5(pid)
        if not md5:
            return None, "Não foi possível ler /proc/<pid>/exe (permissão?)"
        with open(f"/proc/{pid}/exe", "rb") as f:
            elf_class = f.read(5)[4:5]
        return int(md5, 16), {'architecture': 'x64' if elf_class == b'\x02' else 'x86',
                              'num_sections': 0}
    return calculate_pe_checksum(exe_path)

def calculate_pe_checksum(exe_path):
    """Calcula o checksum do executável (mesmo método usado pelo DT)"""
    try:
        with open(exe_path, 'rb') as f:
            # Ler DOS header para encontrar o offset do PE header
            dos_header = f.read(64)
            if dos_header[:2] != b'MZ':
                return None, "Não é um executável PE válido"
            
            pe_offset = struct.unpack('<I', dos_header[60:64])[0]
            
            # Ler PE header
            f.seek(pe_offset)
            pe_sig = f.read(4)
            if pe_sig != b'PE\x00\x00':
                return None, "PE signature inválida"
            
            # Ler COFF header
            coff_header = f.read(20)
            machine = struct.unpack('<H', coff_header[0:2])[0]
            num_sections = struct.unpack('<H', coff_header[2:4])[0]
            timestamp = struct.unpack('<I', coff_header[4:8])[0]
            
            # O Dwarf Therapist usa o timestamp como checksum
            checksum = timestamp
            
            arch = "x64" if machine == 0x8664 else "x86" if machine == 0x14c else f"unknown(0x{machine:x})"
            
            return checksum, {
                'timestamp': timestamp,
                'architecture': arch,
                'num_sections': num_sections,
                'pe_offset': pe_offset
            }
    except Exception as e:
        return None, str(e)

def get_base_address(pid):
    """Obtém a correção de endereço base do processo (Windows: PE; Linux: 0)"""
    try:
        mem = ProcessMemory()
        if not mem.open(pid):
            return None
        try:
            info = mem.get_executable_info()
        finally:
            mem.close()
        return info[0] if info else None
    except Exception as e:
        print(f"Erro ao obter endereço base: {e}")
        return None

def check_existing_layouts(checksum):
    """Verifica se já existe um layout para este checksum"""
    layouts_dir = platform_layout_dir(Path(__file__).resolve().parents[2])
    
    if not layouts_dir.exists():
        return None
    
    for ini_file in layouts_dir.glob("*.ini"):
        try:
            with open(ini_file, 'r') as f:
                content = f.read()
                if f"checksum=0x{checksum:x}" in content.lower() or f"checksum=0x{checksum:08x}" in content.lower():
                    return ini_file.name
        except:
            pass
    
    return None

def create_layout_template(checksum, info, output_path):
    """Cria um template de layout para a nova versão"""
    # Usar o layout mais recente como base
    layouts_dir = platform_layout_dir(Path(__file__).resolve().parents[2])
    
    # Encontrar o layout mais recente
    latest_layout = None
    for ini_file in sorted(layouts_dir.glob("*.ini"), reverse=True):
        if "steam" in ini_file.name.lower():
            latest_layout = ini_file
            break
    
    if not latest_layout:
        print("Não foi possível encontrar um layout base")
        return False
    
    print(f"\nUsando {latest_layout.name} como template base")
    
    with open(latest_layout, 'r') as f:
        content = f.read()
    
    # Substituir informações do cabeçalho
    import re
    content = re.sub(r'checksum=0x[0-9a-fA-F]+', f'checksum=0x{checksum:08x}', content)
    content = re.sub(r'version_name=.*', f'version_name=v0.53.10 {PLATFORM_TAG} STEAM', content)
    content = re.sub(r'complete=true', 'complete=false  ; TEMPLATE - offsets precisam ser atualizados!', content)
    
    # Adicionar comentário de aviso
    header = f"""; ========================================
; TEMPLATE PARA DF v0.53.10
; Criado automaticamente - OFFSETS NÃO VERIFICADOS!
; Checksum: 0x{checksum:08x}
; Data: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}
; ========================================
; 
; Os offsets abaixo são copiados do layout anterior e
; PRECISAM SER ATUALIZADOS para a nova versão do DF.
;
; Use ferramentas como:
; - Ghidra ou IDA Pro para análise estática
; - export-dt-ini.lua (DFHack) para exportar offsets automaticamente
; - Comparar com df-structures do DFHack
;
; ========================================

"""
    content = header + content
    
    with open(output_path, 'w') as f:
        f.write(content)
    
    return True

def main():
    print("=" * 60)
    print("DWARF FORTRESS VERSION SCANNER")
    print("Para criação de Memory Layouts do Dwarf Therapist")
    print("=" * 60)
    print()
    
    # 1. Encontrar processo DF
    print("[1] Procurando processo do Dwarf Fortress...")
    df_proc = find_df_process()
    
    if not df_proc:
        print("    ERRO: Dwarf Fortress não está rodando!")
        print("    Por favor, inicie o jogo antes de executar este script.")
        return
    
    print(f"    Encontrado: {df_proc['name']} (PID: {df_proc['pid']})")
    print(f"    Executável: {df_proc['exe']}")
    print()
    
    # 2. Calcular checksum
    print("[2] Calculando checksum do executável...")
    checksum, info = calculate_checksum(df_proc['exe'], df_proc['pid'])
    
    if checksum is None:
        print(f"    ERRO: {info}")
        return
    
    print(f"    Checksum (timestamp): 0x{checksum:08x}")
    print(f"    Arquitetura: {info['architecture']}")
    print(f"    Seções PE: {info['num_sections']}")
    print()
    
    # 3. Verificar layouts existentes
    print("[3] Verificando layouts existentes...")
    existing = check_existing_layouts(checksum)
    
    if existing:
        print(f"    Layout encontrado: {existing}")
        print("    O Dwarf Therapist já suporta esta versão!")
        return
    else:
        print("    Nenhum layout encontrado para este checksum")
    print()
    
    # 4. Obter endereço base
    print("[4] Obtendo endereço base do processo...")
    base_addr = get_base_address(df_proc['pid'])
    
    if base_addr is not None:
        print(f"    Correção de endereço base: 0x{base_addr:016x}")
        
        # Calcular offset adjustment para x64
        if not IS_LINUX and info['architecture'] == 'x64':
            adjustment = base_addr - 0x140000000
            print(f"    Ajuste para offsets: 0x{adjustment:x}")
    else:
        print("    Não foi possível obter o endereço base")
    print()
    
    # 5. Criar template
    print("[5] Criar template de layout?")
    output_path = platform_layout_dir(Path(__file__).resolve().parents[2]) / f"v0.53.10-steam_{PLATFORM_TAG}.ini"
    
    response = input(f"    Criar template em {output_path.name}? (s/n): ").strip().lower()
    
    if response == 's':
        if create_layout_template(checksum, info, output_path):
            print(f"    Template criado: {output_path}")
            print()
            print("=" * 60)
            print("PRÓXIMOS PASSOS:")
            print("=" * 60)
            print("1. Os offsets no template são CÓPIAS da versão anterior")
            print("2. Use DFHack + export-dt-ini.lua para exportar offsets corretos")
            print("3. Ou compare com df-structures no GitHub do DFHack")
            print("4. Atualize os offsets manualmente no arquivo INI")
            print("5. Teste com o Dwarf Therapist")
        else:
            print("    Erro ao criar template")
    
    print()
    print("=" * 60)
    print("INFORMAÇÕES PARA DESCOBERTA DE OFFSETS:")
    print("=" * 60)
    print(f"Checksum para [info]: checksum=0x{checksum:08x}")
    print(f"Version name sugerido: version_name=v0.53.10 {PLATFORM_TAG} STEAM")
    print()
    print("Recursos úteis:")
    print("- DFHack df-structures: github.com/DFHack/df-structures")
    print("- Script export-dt-ini.lua no DFHack")
    print("- Ghidra com symbols do DFHack")

if __name__ == "__main__":
    main()
