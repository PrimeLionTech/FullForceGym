# 📸 Instruções para Imagens - Full Force Academia

## 🎯 Imagens Essenciais (Prioridade)

### 1. Logo da Academia
- **Arquivo:** `/images/logo.png`
- **Tamanho:** 180x60px
- **Formato:** PNG com fundo transparente
- **Peso máximo:** 20KB
- **Uso:** Header do site

### 2. Open Graph Image (WhatsApp)
- **Arquivo:** `/images/og-image.jpg`
- **Tamanho:** 1200x630px
- **Formato:** JPG otimizado (qualidade 80-85%)
- **Peso máximo:** 150KB
- **Conteúdo sugerido:**
  - Logo Full Force
  - Texto: "+700 Alunos Ativos"
  - Texto: "Academia Matupá-MT"
  - Fundo: Foto da academia ou equipamentos

### 3. Hero Image (Banner Principal)
- **Arquivo:** `/images/hero.jpg`
- **Tamanho:** 1920x1080px
- **Formato:** JPG otimizado (qualidade 80%)
- **Peso máximo:** 300KB
- **Conteúdo sugerido:**
  - Vista geral da academia
  - Equipamentos de musculação
  - Ambiente motivacional

### 4. Favicon
- **Arquivo:** `/images/favicon.png`
- **Tamanho:** 32x32px
- **Formato:** PNG
- **Peso máximo:** 5KB
- **Uso:** Ícone da aba do navegador

---

## 📁 Estrutura de Imagens Recomendada

```
/images/
├── logo.png                   (180x60px, PNG)
├── og-image.jpg              (1200x630px, JPG)
├── hero.jpg                  (1920x1080px, JPG)
├── favicon.png               (32x32px, PNG)
│
├── modalidades/
│   ├── musculacao.jpg        (800x600px)
│   ├── funcional.jpg         (800x600px)
│   ├── personal.jpg          (800x600px)
│   └── avaliacao.jpg         (800x600px)
│
├── galeria/
│   ├── fullforce-01.jpg      (1200x800px)
│   ├── fullforce-02.jpg      (1200x800px)
│   ├── fullforce-03.jpg      (1200x800px)
│   ├── fullforce-04.jpg      (1200x800px)
│   └── fullforce-05.jpg      (1200x800px)
│
└── depoimentos/
    ├── aluno-01.jpg          (400x400px, circular)
    ├── aluno-02.jpg          (400x400px, circular)
    └── aluno-03.jpg          (400x400px, circular)
```

---

## 🛠️ Como Otimizar Imagens

### Opção 1: Squoosh (Online - Recomendado)

1. Acesse: https://squoosh.app
2. Arraste a imagem
3. Selecione formato (JPG ou WebP)
4. Ajuste qualidade: 80% (JPG) ou 75% (WebP)
5. Baixe imagem otimizada

### Opção 2: TinyPNG (Online - PNG)

1. Acesse: https://tinypng.com
2. Arraste imagens PNG
3. Baixe versões otimizadas (redução ~70%)

### Opção 3: Script Automático (Requer Node.js)

```bash
# Instalar sharp (otimizador de imagens)
npm install sharp

# Usar script (se disponível)
node optimize-images.js
```

---

## ✅ Checklist de Qualidade

### Para cada imagem, verificar:

- [ ] **Tamanho correto** (conforme especificações acima)
- [ ] **Peso otimizado** (< 300KB para hero, < 150KB demais)
- [ ] **Formato adequado** (JPG para fotos, PNG para logos)
- [ ] **Nome descritivo** (hero.jpg, logo.png, não IMG_1234.jpg)
- [ ] **Sem metadados** (EXIF removido por privacidade)
- [ ] **Boa iluminação** (fotos bem iluminadas)
- [ ] **Foco correto** (imagens nítidas)
- [ ] **Marca d'água** (se necessário, discreta)

---

## 📷 Dicas de Fotos da Academia

### O que fotografar:

1. **Equipamentos:**
   - Estações de musculação
   - Pesos livres organizados
   - Área funcional
   - Esteiras e bicicletas

2. **Ambiente:**
   - Vista geral (wide angle)
   - Iluminação (preferência natural)
   - Espelhos (limpeza impecável)
   - Vestiários (se permitido)

3. **Pessoas (com autorização):**
   - Alunos treinando (faces desfocadas ou autorizadas)
   - Personal trainers
   - Turmas de funcional
   - Antes/depois (com consentimento por escrito)

### Horários ideais:

- **Manhã (6h-9h):** Luz natural, academia cheia
- **Meio-dia (12h-14h):** Luz forte, menos gente
- **Noite (18h-20h):** Academia lotada, energia alta

### Equipamento:

- **Celular moderno:** Suficiente (iPhone 11+, Samsung S20+)
- **Modo HDR:** Ativado
- **Grid:** Ativado (regra dos terços)
- **Flash:** Desativado (usar luz natural ou ambiente)

---

## 🎨 Versões Responsivas (Opcional - Avançado)

### Criar versões para diferentes telas:

```
hero-desktop.jpg     (1920x1080px)  - Desktop
hero-tablet.jpg      (1200x800px)   - Tablet
hero-mobile.jpg      (800x600px)    - Mobile
```

### Usar no HTML:

```html
<picture>
  <source media="(min-width: 1024px)" srcset="/images/hero-desktop.jpg">
  <source media="(min-width: 768px)" srcset="/images/hero-tablet.jpg">
  <img src="/images/hero-mobile.jpg" alt="Full Force Academia">
</picture>
```

---

## 🚀 Ferramentas Recomendadas

### Edição Rápida:
- **Canva** (grátis): https://canva.com - Templates prontos
- **Photopea** (grátis): https://photopea.com - Photoshop online
- **Remove.bg**: https://remove.bg - Remover fundo

### Otimização:
- **Squoosh**: https://squoosh.app
- **TinyPNG**: https://tinypng.com
- **ImageOptim** (Mac): https://imageoptim.com

### Banco de Imagens (caso precise):
- **Unsplash**: https://unsplash.com (grátis, alta qualidade)
- **Pexels**: https://pexels.com (grátis, sem atribuição)
- **Freepik**: https://freepik.com (grátis com atribuição)

**⚠️ Atenção:** Fotos reais da academia convertem 3-5x mais que stock photos!

---

## 📊 Performance - Metas de Peso

| Tipo | Tamanho Max | Formato | Qualidade |
|------|-------------|---------|-----------|
| Logo | 20KB | PNG | 100% |
| Favicon | 5KB | PNG | 100% |
| Hero | 300KB | JPG/WebP | 80% |
| OG Image | 150KB | JPG | 85% |
| Galeria | 150KB | JPG/WebP | 80% |
| Modalidades | 100KB | JPG/WebP | 80% |
| Depoimentos | 50KB | JPG | 80% |

**Meta geral:** Primeira tela carrega em < 3 segundos (4G)

---

## ✅ Próximos Passos

1. **Tirar/selecionar fotos** da academia
2. **Otimizar imagens** com Squoosh
3. **Salvar na pasta** `/images/`
4. **Testar site** localmente
5. **Deploy** no Netlify

**Tempo estimado:** 1-2 horas (com fotos prontas)

---

**Dúvidas?** Consulte o README.md principal para mais informações.
