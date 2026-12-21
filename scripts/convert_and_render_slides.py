import os
import sys
import time

def convert_pptx_to_pdf(pptx_path, pdf_path):
    print(f"Converting {pptx_path} to {pdf_path}...")
    abs_pptx = os.path.abspath(pptx_path)
    abs_pdf = os.path.abspath(pdf_path)
    
    if os.path.exists(abs_pdf):
        try:
            os.remove(abs_pdf)
        except Exception as e:
            print(f"Warning: could not delete existing pdf: {e}")

    try:
        import win32com.client
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        # powerpoint.Visible = 1
        deck = powerpoint.Presentations.Open(abs_pptx, WithWindow=False)
        # 32 is ppSaveAsPDF
        deck.SaveAs(abs_pdf, 32)
        deck.Close()
        powerpoint.Quit()
        print("Successfully converted PPTX to PDF via PowerPoint COM.")
        return True
    except Exception as e:
        print(f"PowerPoint COM conversion failed: {e}")
        return False

def render_pdf_to_images(pdf_path, output_dir):
    print(f"Rendering {pdf_path} to images in {output_dir}...")
    os.makedirs(output_dir, exist_ok=True)
    import pypdfium2 as pdfium
    
    pdf = pdfium.PdfDocument(pdf_path)
    n_pages = len(pdf)
    print(f"Total pages in PDF: {n_pages}")
    
    image_paths = []
    for page_idx in range(n_pages):
        page = pdf[page_idx]
        image = page.render(scale=2.0).to_pil()
        out_path = os.path.join(output_dir, f"slide_{page_idx+1:02d}.png")
        image.save(out_path)
        image_paths.append(out_path)
        print(f"Rendered Slide {page_idx+1:02d} -> {out_path}")
    
    return image_paths

if __name__ == "__main__":
    pptx_path = "Beauty_Archive_Final_Presentation.pptx"
    pdf_path = "Beauty_Archive_Final_Presentation.pdf"
    rendered_dir = "rendered_slides"
    
    if convert_pptx_to_pdf(pptx_path, pdf_path):
        render_pdf_to_images(pdf_path, rendered_dir)
        print("All done!")
    else:
        sys.exit(1)
