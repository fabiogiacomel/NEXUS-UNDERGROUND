import os
from uuid import uuid4
from ebooklib import epub
from typing import List, Optional

class NexusEpub:
    """
    O Escriba de Alexandria.
    Responsável por converter texto bruto e estruturas em arquivos .epub válidos.
    """

    def __init__(self, title: str, author: str, language: str = 'pt-br'):
        self.book = epub.EpubBook()
        
        # 1. Metadados Básicos (Dublin Core)
        self.book.set_identifier(str(uuid4()))
        self.book.set_title(title)
        self.book.set_language(language)
        self.book.add_author(author)
        
        # Estruturas internas
        self.chapters = []
        self.spine = ['nav'] # 'nav' é o menu de navegação obrigatório
        
    def add_cover(self, image_path: str):
        """Adiciona capa ao livro (se a imagem existir)."""
        if os.path.exists(image_path):
            self.book.set_cover("cover.jpg", open(image_path, 'rb').read())
            self.spine.insert(0, 'cover') # Capa deve ser o primeiro item
            
    def add_chapter(self, title: str, raw_content: str, is_html: bool = False):
        """
        Cria um capítulo.
        Se 'is_html' for False, converte quebras de linha em <p>.
        """
        # Nome do arquivo interno no zip do epub
        filename = f'chapter_{len(self.chapters) + 1}.xhtml'
        
        # Cria o objeto HTML do EbookLib
        c = epub.EpubHtml(title=title, file_name=filename, lang='pt-br')
        
        # Tratamento do Conteúdo (Sanitização Básica)
        if not is_html:
            # Converte texto puro para HTML simples
            content_html = "".join([f"<p>{para}</p>" for para in raw_content.split('\n') if para.strip()])
        else:
            content_html = raw_content

        # Adiciona título H1 para ficar bonito no leitor
        c.content = f'<h1>{title}</h1>{content_html}'
        
        # Adiciona ao livro
        self.book.add_item(c)
        self.chapters.append(c)
        self.spine.append(c) # Adiciona à ordem de leitura

    def compile(self, output_path: str):
        """
        Finaliza o livro:
        1. Gera o Índice (Table of Contents)
        2. Define a ordem de leitura (Spine)
        3. Gera os estilos CSS padrão
        4. Escreve o arquivo no disco
        """
        # Define o Índice
        self.book.toc = (
            epub.Link('intro.xhtml', 'Introdução', 'intro'),
            (epub.Section('Capítulos'), self.chapters)
        )

        # Adiciona arquivos de navegação obrigatórios (NCX e NAV)
        self.book.add_item(epub.EpubNcx())
        self.book.add_item(epub.EpubNav())

        # Estilo CSS Padrão (Cyberpunk Minimalista)
        style = '''
            @namespace epub "http://www.idpf.org/2007/ops";
            body { font-family: Cambria, Liberation Serif, serif; }
            h1 { text-align: right; color: #333; border-bottom: 1px solid #ddd; }
            p { text-align: justify; text-indent: 1em; }
        '''
        nav_css = epub.EpubItem(uid="style_nav", file_name="style/nav.css", media_type="text/css", content=style)
        self.book.add_item(nav_css)

        # Define a ordem final de leitura (Spine)
        self.book.spine = self.spine

        # Escreve o arquivo
        print(f"[SCRIBE] Compilando Grimório em: {output_path}...")
        epub.write_epub(output_path, self.book, {})
        print("[SCRIBE] Compilação Concluída. 📜")
