# import os
# import re
# import time
# import unicodedata
# from deep_translator import GoogleTranslator, MyMemoryTranslator

# IGNORAR_PALAVRAS = {
#     "if", "elif", "else", "for", "while", "match", "break", "continue", "pass",
#     "return", "class", "class_name", "extends", "is", "in", "as", "self", "signal",
#     "func", "static", "const", "enum", "var", "onready", "export", "setget", "tool",
#     "yield", "assert", "await", "preload", "load", "true", "false", "null", "PI", "TAU", "INF", "NAN",
#     "and", "or", "not", "void",
#     "bool", "int", "float", "String", "Vector2", "Vector2i", "Rect2", "Vector3", "Transform2D",
#     "Plane", "Quat", "AABB", "Basis", "Transform3D", "Color", "NodePath", "RID", "Object",
#     "Array", "Dictionary", "PackedByteArray", "PackedInt32Array", "PackedFloat32Array", "PackedStringArray",
#     "_init", "_ready", "_process", "_physics_process", "_input", "_unhandled_input",
#     "_enter_tree", "_exit_tree", "print", "prints", "printt", "push_error", "push_warning",
#     "str", "int", "float", "abs", "sign", "floor", "ceil", "round", "clamp", "lerp", "move_toward",
#     "min", "max", "randi", "randf", "randf_range", "randi_range", "randomize",
#     "move_and_slide", "move_and_collide", "is_on_floor", "is_on_wall", "is_on_ceiling",
#     "get_node", "has_node", "add_child", "remove_child", "queue_free", "instantiate",
#     "connect", "disconnect", "emit_signal", "get_tree", "get_parent", "get_children",
#     "play", "stop", "is_playing", "set_process", "set_physics_process",
#     "position", "global_position", "rotation", "scale", "velocity", "visible", "modulate",
#     "name", "text", "disabled", "monitoring", "monitorable", "flip_h", "flip_v", "animation",
#     "delta", "event", "body", "area"
# }

# class TradutorGDScript:
#     def __init__(self, idioma_destino='en'):
#         self.idioma_destino = idioma_destino
#         self.cache_traducoes = {}
#         self.mapa_identificadores = {}

#     def _traduzir_em_lote(self, lista_textos):
#         # Filtra apenas textos únicos que ainda não foram traduzidos
#         unicos = []
#         for t in lista_textos:
#             t_limpo = t.strip()
#             if t_limpo and not t_limpo.isnumeric() and t_limpo not in self.cache_traducoes and t_limpo not in unicos:
#                 unicos.append(t_limpo)

#         if not unicos:
#             return

#         print(f"Enviando {len(unicos)} itens para tradução em lote...")

#         # Tenta primeiro via GoogleTranslator em lote (1 única requisição para tudo!)
#         try:
#             tradutor_google = GoogleTranslator(source='pt', target=self.idioma_destino)
#             resultados = tradutor_google.translate_batch(unicos)
#             for orig, trad in zip(unicos, resultados):
#                 self.cache_traducoes[orig] = trad if trad else orig
#             return
#         except Exception as e:
#             print(f"Google bloqueou o lote ({e}). Ativando tradutor reserva (MyMemory)...")

#         # Plano B: MyMemoryTranslator (caso o IP esteja temporariamente bloqueado no Google)
#         tradutor_reserva = MyMemoryTranslator(source='pt-BR', target='en-US')
#         for item in unicos:
#             try:
#                 time.sleep(0.5)
#                 trad = tradutor_reserva.translate(item)
#                 self.cache_traducoes[item] = trad if trad else item
#             except Exception as e2:
#                 print(f"Falha também no reserva para '{item}': {e2}")
#                 self.cache_traducoes[item] = item

#     def _formatar_identificador(self, texto_traduzido):
#         sem_acento = ''.join(
#             c for c in unicodedata.normalize('NFD', texto_traduzido)
#             if unicodedata.category(c) != 'Mn'
#         )
#         limpo = re.sub(r'[^a-zA-Z0-9_]', '_', sem_acento.lower())
#         limpo = re.sub(r'_+', '_', limpo).strip('_')
#         return limpo if limpo else "translated_var"

#     def _coletar_identificadores(self, codigo):
#         nomes = set()

#         padrao_decl = re.compile(r'\b(?:var|func|signal|const)\s+([a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*)')
#         for match in padrao_decl.finditer(codigo):
#             nomes.add(match.group(1))

#         padrao_func = re.compile(r'\bfunc\s+[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*\s*\(([^)]*)\)')
#         for match in padrao_func.finditer(codigo):
#             for param in match.group(1).split(','):
#                 nome_param = re.split(r'[:=]', param)[0].strip()
#                 if re.match(r'^[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*$', nome_param):
#                     nomes.add(nome_param)

#         return [n for n in nomes if n not in IGNORAR_PALAVRAS and not n.startswith("_") and len(n) > 1]

#     def traduzir_script(self, codigo):
#         identificadores_brutos = self._coletar_identificadores(codigo)
#         mapa_frases_identificadores = {}
#         textos_para_traduzir = []

#         # 1. Prepara frases dos identificadores
#         for nome in identificadores_brutos:
#             frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', nome).replace("_", " ").strip()
#             mapa_frases_identificadores[nome] = frase
#             textos_para_traduzir.append(frase)

#         # 2. Prepara comentários e strings do código
#         for linha in codigo.splitlines():
#             if "#" in linha:
#                 partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
#                 if len(partes) == 3 and partes[2].strip():
#                     textos_para_traduzir.append(partes[2].strip())
#                     linha_sem_coment = partes[0]
#                 else:
#                     linha_sem_coment = linha
#             else:
#                 linha_sem_coment = linha

#             for match in re.finditer(r'(["\'])(.*?)\1', linha_sem_coment):
#                 conteudo = match.group(2)
#                 if not conteudo.startswith(("res://", "user://", "$", "%", "/")) and not ("_" in conteudo and " " not in conteudo):
#                     if conteudo.strip():
#                         textos_para_traduzir.append(conteudo.strip())

#         # 3. Traduz TUDO de uma vez só!
#         self._traduzir_em_lote(textos_para_traduzir)

#         # 4. Monta o dicionário final de variáveis/funções
#         for nome, frase in mapa_frases_identificadores.items():
#             traducao_bruta = self.cache_traducoes.get(frase, frase)
#             novo_nome = self._formatar_identificador(traducao_bruta)
#             if novo_nome in IGNORAR_PALAVRAS:
#                 novo_nome = f"{novo_nome}_custom"
#             self.mapa_identificadores[nome] = novo_nome
#             print(f"  [Mapeado] {nome} -> {novo_nome}")

#         identificadores_ordenados = sorted(
#             self.mapa_identificadores.items(),
#             key=lambda item: len(item[0]),
#             reverse=True
#         )

#         # 5. Aplica as traduções no código
#         linhas_traduzidas = []
#         for linha in codigo.splitlines():
#             comentario = ""
#             if "#" in linha:
#                 partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
#                 if len(partes) == 3:
#                     linha_codigo = partes[0]
#                     texto_comentario = partes[2].strip()
#                     trad_coment = self.cache_traducoes.get(texto_comentario, texto_comentario)
#                     comentario = f" # {trad_coment}" if texto_comentario else " #"
#                 else:
#                     linha_codigo = linha
#             else:
#                 linha_codigo = linha

#             strings_salvas = []
#             def substituir_string(match):
#                 aspas = match.group(1)
#                 conteudo = match.group(2)
#                 if conteudo.startswith(("res://", "user://", "$", "%", "/")) or ("_" in conteudo and " " not in conteudo):
#                     traduzida = conteudo
#                 else:
#                     traduzida = self.cache_traducoes.get(conteudo.strip(), conteudo)
#                 placeholder = f"__STR_{len(strings_salvas)}__"
#                 strings_salvas.append(f"{aspas}{traduzida}{aspas}")
#                 return placeholder

#             linha_sem_strings = re.sub(r'(["\'])(.*?)\1', substituir_string, linha_codigo)

#             for original, traduzido in identificadores_ordenados:
#                 padrao = rf'(?<![a-zA-ZÀ-ÿ0-9_.]){re.escape(original)}(?![a-zA-ZÀ-ÿ0-9_])'
#                 linha_sem_strings = re.sub(padrao, traduzido, linha_sem_strings)

#             for idx, str_original in enumerate(strings_salvas):
#                 linha_sem_strings = linha_sem_strings.replace(f"__STR_{idx}__", str_original)

#             linhas_traduzidas.append(linha_sem_strings + comentario)

#         return "\n".join(linhas_traduzidas)

#     def traduzir_arquivo(self, caminho_entrada, caminho_saida=None):
#         if not os.path.exists(caminho_entrada):
#             print(f"Erro: O arquivo '{caminho_entrada}' não foi encontrado.")
#             return

#         if caminho_saida is None:
#             nome_base, extensao = os.path.splitext(caminho_entrada)
#             caminho_saida = f"{nome_base}_en{extensao}"

#         print(f"Lendo '{caminho_entrada}'...")
#         with open(caminho_entrada, 'r', encoding='utf-8') as arquivo:
#             codigo_original = arquivo.read()

#         codigo_traduzido = self.traduzir_script(codigo_original)

#         with open(caminho_saida, 'w', encoding='utf-8') as arquivo:
#             arquivo.write(codigo_traduzido)

#         print(f"\nConcluído! Arquivo salvo em: '{caminho_saida}'")


# if __name__ == "__main__":
#     tradutor = TradutorGDScript(idioma_destino='en')
#     arquivo_para_traduzir = r"C:\Users\Dell\Documents\platformer-godot-2d\Scripts\character_body_2d.gd"
#     tradutor.traduzir_arquivo(arquivo_para_traduzir)

import os
import re
import time
import unicodedata
from deep_translator import GoogleTranslator, MyMemoryTranslator

IGNORAR_PALAVRAS = {
    "if", "elif", "else", "for", "while", "match", "break", "continue", "pass",
    "return", "class", "class_name", "extends", "is", "in", "as", "self", "signal",
    "func", "static", "const", "enum", "var", "onready", "export", "setget", "tool",
    "yield", "assert", "await", "preload", "load", "true", "false", "null", "PI", "TAU", "INF", "NAN",
    "and", "or", "not", "void",
    "bool", "int", "float", "String", "Vector2", "Vector2i", "Rect2", "Vector3", "Transform2D",
    "Plane", "Quat", "AABB", "Basis", "Transform3D", "Color", "NodePath", "RID", "Object",
    "Array", "Dictionary", "PackedByteArray", "PackedInt32Array", "PackedFloat32Array", "PackedStringArray",
    "_init", "_ready", "_process", "_physics_process", "_input", "_unhandled_input",
    "_enter_tree", "_exit_tree", "print", "prints", "printt", "push_error", "push_warning",
    "str", "int", "float", "abs", "sign", "floor", "ceil", "round", "clamp", "lerp", "move_toward",
    "min", "max", "randi", "randf", "randf_range", "randi_range", "randomize",
    "move_and_slide", "move_and_collide", "is_on_floor", "is_on_wall", "is_on_ceiling",
    "get_node", "has_node", "add_child", "remove_child", "queue_free", "instantiate",
    "connect", "disconnect", "emit_signal", "get_tree", "get_parent", "get_children",
    "play", "stop", "is_playing", "set_process", "set_physics_process",
    "position", "global_position", "rotation", "scale", "velocity", "visible", "modulate",
    "name", "text", "disabled", "monitoring", "monitorable", "flip_h", "flip_v", "animation",
    "delta", "event", "body", "area", "x", "y", "z", "w"
}

class TradutorPastaGDScript:
    def __init__(self, idioma_destino='en'):
        self.idioma_destino = idioma_destino
        self.cache_traducoes = {}
        self.mapa_global_identificadores = {}

    def _traduzir_em_lote(self, lista_textos):
        unicos = []
        for t in lista_textos:
            t_limpo = t.strip()
            if t_limpo and not t_limpo.isnumeric() and t_limpo not in self.cache_traducoes and t_limpo not in unicos:
                unicos.append(t_limpo)

        if not unicos:
            return

        print(f"Enviando {len(unicos)} itens únicos para tradução...")

        tamanho_bloco = 50
        for i in range(0, len(unicos), tamanho_bloco):
            bloco = unicos[i:i + tamanho_bloco]
            try:
                tradutor_google = GoogleTranslator(source='pt', target=self.idioma_destino)
                resultados = tradutor_google.translate_batch(bloco)
                for orig, trad in zip(bloco, resultados):
                    self.cache_traducoes[orig] = trad if trad else orig
                time.sleep(0.5)
            except Exception as e:
                print(f"Google bloqueou ({e}). Usando tradutor reserva (MyMemory)...")
                tradutor_reserva = MyMemoryTranslator(source='pt-BR', target='en-US')
                for item in bloco:
                    try:
                        time.sleep(0.5)
                        trad = tradutor_reserva.translate(item)
                        self.cache_traducoes[item] = trad if trad else item
                    except Exception:
                        self.cache_traducoes[item] = item

    def _formatar_identificador(self, texto_traduzido):
        sem_acento = ''.join(
            c for c in unicodedata.normalize('NFD', texto_traduzido)
            if unicodedata.category(c) != 'Mn'
        )
        limpo = re.sub(r'[^a-zA-Z0-9_]', '_', sem_acento.lower())
        limpo = re.sub(r'_+', '_', limpo).strip('_')
        return limpo if limpo else "translated_var"

    def _extrair_itens_do_codigo(self, codigo):
        nomes = set()
        textos = []

        padrao_decl = re.compile(r'\b(?:var|func|signal|const)\s+([a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*)')
        for match in padrao_decl.finditer(codigo):
            nomes.add(match.group(1))

        padrao_func = re.compile(r'\bfunc\s+[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*\s*\(([^)]*)\)')
        for match in padrao_func.finditer(codigo):
            for param in match.group(1).split(','):
                nome_param = re.split(r'[:=]', param)[0].strip()
                if re.match(r'^[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*$', nome_param):
                    nomes.add(nome_param)

        for linha in codigo.splitlines():
            if "#" in linha:
                partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
                if len(partes) == 3 and partes[2].strip():
                    textos.append(partes[2].strip())
                    linha_sem_coment = partes[0]
                else:
                    linha_sem_coment = linha
            else:
                linha_sem_coment = linha

            for match in re.finditer(r'(["\'])(.*?)\1', linha_sem_coment):
                conteudo = match.group(2)
               # Só traduz strings se tiverem pelo menos um espaço (frases reais) e não forem caminhos
                if " " in conteudo.strip() and not conteudo.startswith(("res://", "user://", "$", "%", "/")):
                    textos.append(conteudo.strip())

        nomes_filtrados = [n for n in nomes if n not in IGNORAR_PALAVRAS and not n.startswith("_") and len(n) > 1]
        return nomes_filtrados, textos

    def _aplicar_traducao_no_codigo(self, codigo, identificadores_ordenados):
        linhas_traduzidas = []
        for linha in codigo.splitlines():
            comentario = ""
            if "#" in linha:
                partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
                if len(partes) == 3:
                    linha_codigo = partes[0]
                    texto_comentario = partes[2].strip()
                    trad_coment = self.cache_traducoes.get(texto_comentario, texto_comentario)
                    comentario = f" # {trad_coment}" if texto_comentario else " #"
                else:
                    linha_codigo = linha
            else:
                linha_codigo = linha

            strings_salvas = []
            def substituir_string(match):
                aspas = match.group(1)
                conteudo = match.group(2)
                if conteudo.startswith(("res://", "user://", "$", "%", "/")) or ("_" in conteudo and " " not in conteudo):
                    traduzida = conteudo
                else:
                    traduzida = self.cache_traducoes.get(conteudo.strip(), conteudo)
                marcador = f"TOKENSTR{len(strings_salvas)}END"
                strings_salvas.append(f"{aspas}{traduzida}{aspas}")
                return marcador

            linha_sem_strings = re.sub(r'(["\'])(.*?)\1', substituir_string, linha_codigo)

            for original, traduzido in identificadores_ordenados:
                padrao = rf'(?<![a-zA-ZÀ-ÿ0-9_]){re.escape(original)}(?![a-zA-ZÀ-ÿ0-9_])'
                linha_sem_strings = re.sub(padrao, traduzido, linha_sem_strings)

            for idx, str_original in enumerate(strings_salvas):
                linha_sem_strings = linha_sem_strings.replace(f"TOKENSTR{idx}END", str_original)

            linhas_traduzidas.append(linha_sem_strings + comentario)

        return "\n".join(linhas_traduzidas)

    def traduzir_pasta(self, caminho_pasta, incluir_subpastas=False):
        if not os.path.isdir(caminho_pasta):
            print(f"Erro: A pasta '{caminho_pasta}' não existe.")
            return

        arquivos_gd = []
        if incluir_subpastas:
            for raiz, _, arquivos in os.walk(caminho_pasta):
                if "traduzidos_en" in raiz:
                    continue
                for arq in arquivos:
                    if arq.endswith(".gd"):
                        arquivos_gd.append(os.path.join(raiz, arq))
        else:
            for arq in os.listdir(caminho_pasta):
                caminho_completo = os.path.join(caminho_pasta, arq)
                if os.path.isfile(caminho_completo) and arq.endswith(".gd"):
                    arquivos_gd.append(caminho_completo)

        if not arquivos_gd:
            print("Nenhum arquivo .gd encontrado nessa pasta.")
            return

        print(f"Encontrados {len(arquivos_gd)} arquivos .gd. Analisando...")

        conteudos_arquivos = {}
        todos_identificadores = set()
        todos_textos = []

        for caminho in arquivos_gd:
            with open(caminho, 'r', encoding='utf-8') as f:
                codigo = f.read()
                conteudos_arquivos[caminho] = codigo
                nomes, textos = self._extrair_itens_do_codigo(codigo)
                todos_identificadores.update(nomes)
                todos_textos.extend(textos)

        mapa_frases = {}
        for nome in todos_identificadores:
            frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', nome).replace("_", " ").strip()
            mapa_frases[nome] = frase
            todos_textos.append(frase)

        self._traduzir_em_lote(todos_textos)

        print("\nDicionário Global de Tradução:")
        for nome, frase in sorted(mapa_frases.items()):
            traducao_bruta = self.cache_traducoes.get(frase, frase)
            novo_nome = self._formatar_identificador(traducao_bruta)
            if novo_nome in IGNORAR_PALAVRAS:
                novo_nome = f"{novo_nome}_custom"
            self.mapa_global_identificadores[nome] = novo_nome
            print(f"  {nome} -> {novo_nome}")

        identificadores_ordenados = sorted(
            self.mapa_global_identificadores.items(),
            key=lambda item: len(item[0]),
            reverse=True
        )

        pasta_saida = os.path.join(caminho_pasta, "traduzidos_en")
        os.makedirs(pasta_saida, exist_ok=True)

        print(f"\nSalvando arquivos traduzidos em '{pasta_saida}'...")
        for caminho_orig, codigo_orig in conteudos_arquivos.items():
            codigo_novo = self._aplicar_traducao_no_codigo(codigo_orig, identificadores_ordenados)

            relativo = os.path.relpath(caminho_orig, caminho_pasta)
            destino = os.path.join(pasta_saida, relativo)
            os.makedirs(os.path.dirname(destino), exist_ok=True)

            with open(destino, 'w', encoding='utf-8') as f:
                f.write(codigo_novo)
            print(f"  [Salvo] {relativo}")

        print("\nProcesso finalizado com sucesso!")

    def preparar_traducao(self, caminho_pasta, incluir_subpastas=False):
        if not os.path.isdir(caminho_pasta):
            raise FileNotFoundError(f"A pasta '{caminho_pasta}' não existe.")

        arquivos_gd = []
        if incluir_subpastas:
            for raiz, _, arquivos in os.walk(caminho_pasta):
                if "traduzidos_en" in raiz:
                    continue
                for arq in arquivos:
                    if arq.endswith(".gd"):
                        arquivos_gd.append(os.path.join(raiz, arq))
        else:
            for arq in os.listdir(caminho_pasta):
                caminho_completo = os.path.join(caminho_pasta, arq)
                if os.path.isfile(caminho_completo) and arq.endswith(".gd"):
                    arquivos_gd.append(caminho_completo)

        if not arquivos_gd:
            raise ValueError("Nenhum arquivo .gd encontrado nessa pasta.")

        self.conteudos_arquivos = {}
        todos_identificadores = set()
        todos_textos = []

        for caminho in arquivos_gd:
            with open(caminho, 'r', encoding='utf-8') as f:
                codigo = f.read()
                self.conteudos_arquivos[caminho] = codigo
                nomes, textos = self._extrair_itens_do_codigo(codigo)
                todos_identificadores.update(nomes)
                todos_textos.extend(textos)

        mapa_frases = {}
        for nome in todos_identificadores:
            frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', nome).replace("_", " ").strip()
            mapa_frases[nome] = frase
            todos_textos.append(frase)

        self._traduzir_em_lote(todos_textos)

        self.mapa_global_identificadores = {}
        for nome, frase in sorted(mapa_frases.items()):
            traducao_bruta = self.cache_traducoes.get(frase, frase)
            novo_nome = self._formatar_identificador(traducao_bruta)
            if novo_nome in IGNORAR_PALAVRAS:
                novo_nome = f"{novo_nome}_custom"
            self.mapa_global_identificadores[nome] = novo_nome

        return self.mapa_global_identificadores

    def salvar_arquivos_editados(self, caminho_pasta, mapa_final):
        identificadores_ordenados = sorted(
            mapa_final.items(),
            key=lambda item: len(item[0]),
            reverse=True
        )

        pasta_saida = os.path.join(caminho_pasta, f"traduzidos_{self.idioma_destino}")
        os.makedirs(pasta_saida, exist_ok=True)

        for caminho_orig, codigo_orig in self.conteudos_arquivos.items():
            codigo_novo = self._aplicar_traducao_no_codigo(codigo_orig, identificadores_ordenados)
            relativo = os.path.relpath(caminho_orig, caminho_pasta)
            destino = os.path.join(pasta_saida, relativo)
            os.makedirs(os.path.dirname(destino), exist_ok=True)

            with open(destino, 'w', encoding='utf-8') as f:
                f.write(codigo_novo)

        return pasta_saida


tradutor = TradutorPastaGDScript(idioma_destino='en')
pasta_dos_scripts = r"C:\Users\Dell\Documents\platformer-godot-2d\Scripts"
tradutor.traduzir_pasta(pasta_dos_scripts, incluir_subpastas=False)
