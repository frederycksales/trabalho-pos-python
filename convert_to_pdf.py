#!/usr/bin/env python3
"""
Conversor de Markdown para PDF
Suporta múltiplos métodos de conversão

Uso:
    python convert_to_pdf.py <arquivo.md>
    python convert_to_pdf.py my-hard-skills.md
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

# Configurações globais (serão definidas durante execução)
PAPER_SIZE = 'A4'
MARGIN_CM = 1.5
PAPER_SIZE_PANDOC = 'a4paper'

def check_command(cmd):
    """Verifica se um comando está disponível no sistema"""
    try:
        subprocess.run([cmd, '--version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def install_package(packages):
    """
    Instala pacotes Python via pip.
    packages: string ou lista de strings com nomes dos pacotes
    Retorna True se instalação foi bem sucedida, False caso contrário
    """
    if isinstance(packages, str):
        packages = [packages]
    
    print(f"\n📦 Instalando dependências: {', '.join(packages)}")
    try:
        cmd = [sys.executable, '-m', 'pip', 'install', '--quiet'] + packages
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✅ Dependências instaladas com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar pacotes: {e.stderr}")
        return False

def method_1_pandoc(input_file, output_file):
    """
    Método 1: Pandoc (RECOMENDADO)
    - Melhor qualidade de conversão
    - Suporta tabelas complexas, code blocks, etc
    - Requer: pandoc + texlive-xetex
    """
    print("\n🔷 Método 1: Usando Pandoc")
    
    if not check_command('pandoc'):
        print("❌ Pandoc não encontrado!")
        print("   Instale com: sudo apt install pandoc texlive-xetex")
        return False
    
    try:
        # Comando pandoc com configurações otimizadas
        # geometry aceita especificação de papel e margens, ex: 'a4paper,margin=1.5cm'
        geometry_value = f"{PAPER_SIZE_PANDOC},margin={MARGIN_CM}cm"
        cmd = [
            'pandoc',
            input_file,
            '-o', output_file,
            '--pdf-engine=xelatex',
            '--variable', f'geometry:{geometry_value}',
            '--variable', 'fontsize=11pt',
            '--variable', 'linestretch=1.5',
            '--toc',  # Table of Contents
            '--toc-depth=2',
            '--highlight-style=tango',  # Syntax highlighting
            '-V', 'colorlinks=true',
            '-V', 'linkcolor=blue',
            '-V', 'urlcolor=blue',
        ]
        
        print(f"   Executando: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✅ PDF gerado com sucesso: {output_file}")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao executar pandoc: {e.stderr}")
        return False

def method_2_weasyprint(input_file, output_file):
    """
    Método 2: WeasyPrint (Python puro)
    - Não requer LaTeX
    - Converte Markdown → HTML → PDF
    - Requer: pip install markdown weasyprint
    """
    print("\n🔷 Método 2: Usando WeasyPrint (Python)")
    
    try:
        import markdown
        from weasyprint import HTML, CSS
    except ImportError:
        print("⚠️  Bibliotecas não encontradas. Tentando instalar automaticamente...")
        if not install_package(['markdown', 'weasyprint']):
            print("❌ Falha ao instalar dependências.")
            print("   Tente manualmente: pip install markdown weasyprint")
            return False
        # Tentar importar novamente após instalação
        try:
            import markdown
            from weasyprint import HTML, CSS
        except ImportError:
            print("❌ Falha ao importar bibliotecas mesmo após instalação.")
            return False
    
    try:
        # Ler o arquivo Markdown
        with open(input_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Converter Markdown para HTML
        html_content = markdown.markdown(
            md_content,
            extensions=[
                'tables',
                'fenced_code',
                'codehilite',
                'toc',
                'sane_lists'
            ]
        )
        
        # Adicionar CSS para melhor formatação
        # Ajustar tamanho de página e margens via @page
        styled_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                @page {{
                    size: {PAPER_SIZE};
                    margin: {MARGIN_CM}cm;
                }}
                body {{
                    font-family: 'Liberation Serif', 'DejaVu Serif', serif;
                    font-size: 11pt;
                    line-height: 1.6;
                    color: #333;
                }}
                h1 {{
                    font-size: 20pt;
                    color: #1a1a1a;
                    border-bottom: 2px solid #333;
                    padding-bottom: 10px;
                }}
                h2 {{
                    font-size: 16pt;
                    color: #2a2a2a;
                    margin-top: 20px;
                    border-bottom: 1px solid #999;
                }}
                h3 {{
                    font-size: 13pt;
                    color: #3a3a3a;
                }}
                code {{
                    background-color: #f4f4f4;
                    padding: 2px 5px;
                    border-radius: 3px;
                    font-family: 'DejaVu Sans Mono', monospace;
                    font-size: 9pt;
                }}
                pre {{
                    background-color: #f4f4f4;
                    padding: 10px;
                    border-radius: 5px;
                    overflow-x: auto;
                    font-size: 9pt;
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    margin: 15px 0;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: left;
                }}
                th {{
                    background-color: #f2f2f2;
                    font-weight: bold;
                }}
                blockquote {{
                    border-left: 4px solid #ddd;
                    padding-left: 15px;
                    color: #666;
                    font-style: italic;
                }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
        
        # Converter HTML para PDF
        HTML(string=styled_html).write_pdf(output_file)
        print(f"✅ PDF gerado com sucesso: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def method_3_md2pdf(input_file, output_file):
    """
    Método 3: md2pdf (Python - Simples)
    - Mais simples, mas menos features
    - Requer: pip install md2pdf
    """
    print("\n🔷 Método 3: Usando md2pdf")
    
    try:
        from md2pdf.core import md2pdf
    except ImportError:
        print("⚠️  Biblioteca md2pdf não encontrada. Tentando instalar automaticamente...")
        if not install_package('md2pdf'):
            print("❌ Falha ao instalar dependências.")
            print("   Tente manualmente: pip install md2pdf")
            return False
        # Tentar importar novamente após instalação
        try:
            from md2pdf.core import md2pdf
        except ImportError:
            print("❌ Falha ao importar biblioteca mesmo após instalação.")
            return False
    
    try:
        # md2pdf accepts a css file for styling; we will generate a small CSS to set page size/margins
        css_temp = None
        try:
            import tempfile
            css_temp = tempfile.NamedTemporaryFile(delete=False, suffix='.css')
            css_content = f"""
            @page {{ size: {PAPER_SIZE}; margin: {MARGIN_CM}cm; }}
            body {{ font-family: 'DejaVu Serif', serif; font-size:11pt; line-height:1.5; }}
            """
            css_temp.write(css_content.encode('utf-8'))
            css_temp.flush()

            md2pdf(
                output_file,
                md_file_path=input_file,
                css_file_path=css_temp.name,
                base_url=None
            )
        finally:
            if css_temp:
                try:
                    css_temp.close()
                except Exception:
                    pass
        print(f"✅ PDF gerado com sucesso: {output_file}")
        return True
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def method_4_pypandoc(input_file, output_file):
    """
    Método 4: PyPandoc (Python wrapper para Pandoc)
    - Combina Python + Pandoc
    - Requer: pip install pypandoc + pandoc instalado
    """
    print("\n🔷 Método 4: Usando PyPandoc")
    
    try:
        import pypandoc
    except ImportError:
        print("⚠️  Biblioteca pypandoc não encontrada. Tentando instalar automaticamente...")
        if not install_package('pypandoc'):
            print("❌ Falha ao instalar dependências.")
            print("   Tente manualmente: pip install pypandoc")
            return False
        # Tentar importar novamente após instalação
        try:
            import pypandoc
        except ImportError:
            print("❌ Falha ao importar biblioteca mesmo após instalação.")
            return False
    
    if not check_command('pandoc'):
        print("❌ Pandoc não encontrado (necessário para pypandoc)!")
        print("   Instale com: sudo apt install pandoc texlive-xetex")
        return False
    
    try:
        geometry_value = f"{PAPER_SIZE_PANDOC},margin={MARGIN_CM}cm"
        pypandoc.convert_file(
            input_file,
            'pdf',
            outputfile=output_file,
            extra_args=[
                '--pdf-engine=xelatex',
                f'--variable=geometry:{geometry_value}',
                '--variable=fontsize=11pt',
                '--toc',
                '--highlight-style=tango'
            ]
        )
        print(f"✅ PDF gerado com sucesso: {output_file}")
        return True
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def main():
    """Função principal"""
    global PAPER_SIZE, MARGIN_CM, PAPER_SIZE_PANDOC
    
    # Parser de argumentos
    parser = argparse.ArgumentParser(
        description='Conversor de Markdown para PDF',
        epilog='Exemplo: python convert_to_pdf.py documento.md'
    )
    parser.add_argument(
        'arquivo',
        help='Arquivo Markdown (.md) a ser convertido para PDF'
    )
    
    args = parser.parse_args()
    input_file = args.arquivo
    
    print("=" * 70)
    print("📄 CONVERSOR MARKDOWN → PDF")
    print("=" * 70)
    
    # Verificar se arquivo existe
    if not os.path.exists(input_file):
        print(f"\n❌ Arquivo não encontrado: {input_file}")
        print(f"   Certifique-se de que o arquivo existe no diretório: {os.getcwd()}")
        sys.exit(1)
    
    # Verificar extensão
    if not input_file.lower().endswith('.md'):
        print(f"\n⚠️  Aviso: O arquivo '{input_file}' não tem extensão .md")
        continuar = input("   Deseja continuar mesmo assim? [s/N]: ").strip().lower()
        if continuar not in ['s', 'sim', 'y', 'yes']:
            print("👋 Saindo...")
            sys.exit(0)
    
    # Arquivo de saída
    output_file = str(Path(input_file).with_suffix('.pdf'))
    
    print(f"\n📥 Arquivo de entrada: {input_file}")
    print(f"📤 Arquivo de saída: {output_file}")
    
    # Menu inicial: Modo rápido ou personalizado
    print("\n" + "=" * 70)
    print("Escolha o modo de conversão:")
    print("=" * 70)
    print("1. 🚀 Rápido (Padrão: A4, margem 1.5cm, método automático)")
    print("2. ⚙️  Personalizado (Definir papel, margem e método)")
    print("0. Sair")
    print("=" * 70)
    
    modo = input("\nEscolha uma opção [1/2/0]: ").strip()
    
    if modo == '0':
        print("\n👋 Saindo...")
        sys.exit(0)
    
    elif modo == '1':
        # Modo rápido - usar configurações padrão
        PAPER_SIZE = 'A4'
        MARGIN_CM = 1.5
        PAPER_SIZE_PANDOC = 'a4paper'
        
        print("\n🚀 Modo Rápido selecionado!")
        print(f"   • Papel: {PAPER_SIZE}")
        print(f"   • Margem: {MARGIN_CM}cm")
        print("   • Método: Automático (tentará todos)")
        
        # Tentar todos os métodos
        methods = [method_1_pandoc, method_2_weasyprint, method_3_md2pdf, method_4_pypandoc]
        success = False
        for method in methods:
            if method(input_file, output_file):
                success = True
                break
        
        if not success:
            print("\n❌ Nenhum método funcionou. Veja as instruções de instalação acima.")
            sys.exit(1)
    
    elif modo == '2':
        # Modo personalizado
        print("\n⚙️  Modo Personalizado")
        
        # Configuração do papel
        valid_sizes = ['A5', 'A4', 'LETTER', 'LEGAL', 'OFFICIO', 'A3']
        default_size = 'A4'
        default_margin = 1.5
        
        print("\n" + "-" * 40)
        print("Escolha um tamanho de papel:")
        for i, s in enumerate(valid_sizes, start=1):
            print(f"  {i}. {s}")
        choice_size = input(f"Escolha [1-{len(valid_sizes)}] ou digite o nome [{default_size}]: ").strip()
        
        if not choice_size:
            PAPER_SIZE = default_size
        elif choice_size.isdigit():
            idx = int(choice_size)
            if 1 <= idx <= len(valid_sizes):
                PAPER_SIZE = valid_sizes[idx-1]
            else:
                print(f"Opção numérica inválida. Usando padrão {default_size}.")
                PAPER_SIZE = default_size
        else:
            normalized = choice_size.strip().upper()
            matches = [s for s in valid_sizes if s.upper() == normalized]
            if matches:
                PAPER_SIZE = matches[0]
            else:
                print(f"Nome de papel '{choice_size}' não reconhecido. Usando padrão {default_size}.")
                PAPER_SIZE = default_size

        # Margem em centímetros
        margin_input = input(f"Margem em cm (número) [{default_margin}]: ").strip() or str(default_margin)
        try:
            MARGIN_CM = float(margin_input)
            if MARGIN_CM < 0 or MARGIN_CM > 5:
                print("Margem fora do intervalo razoável (0-5cm). Usando padrão.")
                MARGIN_CM = default_margin
        except ValueError:
            print("Valor de margem inválido. Usando padrão.")
            MARGIN_CM = default_margin

        # Mapear para valores aceitos pelo LaTeX/geometria
        size_map = {
            'A3': 'a3paper',
            'A4': 'a4paper',
            'A5': 'a5paper',
            'LETTER': 'letterpaper',
            'LEGAL': 'legalpaper',
            'OFFICIO': 'paperwidth=216mm,paperheight=330mm'
        }
        PAPER_SIZE_PANDOC = size_map.get(PAPER_SIZE.upper(), PAPER_SIZE.lower())
        
        # Menu de seleção do método
        print("\n" + "-" * 40)
        print("Escolha o método de conversão:")
        print("-" * 40)
        print("1. Pandoc (RECOMENDADO - melhor qualidade)")
        print("2. WeasyPrint (Python puro, sem LaTeX)")
        print("3. md2pdf (Simples e rápido)")
        print("4. PyPandoc (Python + Pandoc)")
        print("5. Tentar todos os métodos disponíveis")
        print("-" * 40)
        
        choice = input("Escolha uma opção [1-5]: ").strip()
        
        methods = {
            '1': method_1_pandoc,
            '2': method_2_weasyprint,
            '3': method_3_md2pdf,
            '4': method_4_pypandoc
        }
        
        if choice == '5':
            print("\n🔄 Tentando todos os métodos disponíveis...")
            success = False
            for name, method in methods.items():
                if method(input_file, output_file):
                    success = True
                    break
            
            if not success:
                print("\n❌ Nenhum método funcionou. Veja as instruções de instalação acima.")
                sys.exit(1)
        
        elif choice in methods:
            if not methods[choice](input_file, output_file):
                print("\n❌ Conversão falhou. Tente outro método.")
                sys.exit(1)
        
        else:
            print("\n❌ Opção inválida! Usando método automático...")
            success = False
            for name, method in methods.items():
                if method(input_file, output_file):
                    success = True
                    break
            if not success:
                print("\n❌ Nenhum método funcionou.")
                sys.exit(1)
    
    else:
        print("\n❌ Opção inválida!")
        sys.exit(1)
    
    # Verificar se arquivo foi criado
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file) / 1024  # KB
        print(f"\n✅ Sucesso! PDF gerado: {output_file} ({file_size:.1f} KB)")
        print(f"   Abra com: xdg-open {output_file}")
    else:
        print(f"\n❌ Erro: arquivo {output_file} não foi criado")
        sys.exit(1)

if __name__ == "__main__":
    main()
