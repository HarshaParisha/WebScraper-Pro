# Importing Required Libraries

# For Frontend(Provides Interface) and Deployment
import streamlit as st

# requests is used to get access to the website or in other words connect to the website
import requests

# Beautiful Soup 4 is a Python library that makes it easy to scrape information from web pages.
# It provides Pythonic idioms for iterating, searching, and modifying the parse tree.
# The library sits atop an HTML or XML parser.
from bs4 import BeautifulSoup

# For Reading PDF Files and Manipulation in PDF Files
import PyPDF2

# For Reading PDF Files Bytes by Bytes Instead of Downloading them
from io import BytesIO

# For Parsing and Joining Links
from urllib.parse import urlparse, urljoin

# For Rendering in Zip File
import zipfile

# Importing os module to get size of zip file and limit it so that it stops after a certain limit is reached
import os

# Consistent Zipfile Naming
ZIP_PDF_FILENAME = "Zip_File_PDF.zip"
ZIP_IMAGE_FILENAME = "Zip_File_Image.zip"

# Adding Variables for Visited Links so that we do not visit them again while scraping
# Initialize visited_links in session state
visited_links = []

# Set a maximum size for the zip file in bytes
MAX_ZIP_FILE_SIZE = 1024 * 1024 * 100  # 100 MB


# Send an HTTP request to the URL of the webpage we want to access
# Defining Function for Requesting Access to link/Establishing Connection
def establish_Connection(link):
    try:
        # Connecting to Website
        r = requests.get(link)
        # Create a BeautifulSoup object and parse the HTML content
        # lxml is capable of parsing both HTML and XML Content
        soup = BeautifulSoup(r.content, "lxml")
        # Returning Soup object to use it later
        return soup

    except:
        # If utitlity is embedded links or main website data we will notify the user about the failure
        if utility == "Embedded Links" or utility == "Main Website Text Data":
            st.write(
                f"Connection to {link} cannot be established. Try with another Website"
            )

        # Else we will just pass or do nothing as we will use this function later in recursion and we do not need to
        # Notify user about each embedded website failure
        else:
            pass


# Scraping Text data from Website and rendering in a text file
def save_to_file(text, fname):
    if text:
        if isinstance(text, list):
            data = "\n".join(text)
        else:
            data = text
        st.download_button(
            label="Download Text File",
            data=data,
            file_name=fname,
            key=f"download_button_{fname}",  # Unique key for each download button
        )
    else:
        st.write("Website has No Data!!")


# Function for Printing Data Scraped
def button_Print(text, statement):
    if text is not None:
        # Button for user to see data scraped without downloading
        # Create a button, that when clicked, shows a text
        if st.button(statement):
            st.write(text)


# Function for Link Checking
def link_Check(link):
    link_lower = (
        link.lower().split("?")[0].split("#")[0]
    )  # Remove query params and fragments

    # For Pdf Link
    if link_lower.endswith(".pdf"):
        st.write("This is a PDF File.")
        return "pdf"

    # For Image Link
    elif any(
        link_lower.endswith(ext) for ext in [".jpeg", ".jpg", ".png", ".svg", ".webp"]
    ):
        st.write("This is an Image File.")
        return "img"

    # For Normal Link
    else:
        return 1


# Defining Functions of Web Scraping


# Function 1
# Getting Embedded Links from a Website
def embedded_links(link):
    try:
        if link_Check(link) == 1:
            soup = establish_Connection(link)
            if not soup:
                return []
            links = soup.find_all("a")

            if links:
                embed_link = set()
                for link_tag in links:
                    href = link_tag.get("href")
                    if href and not href.startswith("#"):
                        absolute_link = urljoin(link, href)
                        embed_link.add(absolute_link)

                if embed_link:
                    embed_link = list(embed_link)
                    if utility == "Embedded Links":
                        fname = f"{domain_name.capitalize()}_Embedded_links_Website.txt"
                        save_to_file(embed_link, fname)
                        button_Print(embed_link, "See Embedded Links")
                    else:
                        return embed_link
                else:
                    if utility == "Embedded Links":
                        st.write("Website Has No Embedded Links!!")
                    return []
            else:
                if utility == "Embedded Links":
                    st.write("Website Has No Embedded Links!!")
                return []
        else:
            if utility == "Embedded Links":
                st.write("Provided link is not a normal webpage link.")
            return []
    except Exception as e:
        st.write(f"Error in embedded_links: {e}")
        return []


# Function 2
# Getting Main Website Text Data
def main_website_text_Data(link):
    global visited_links

    try:

        # For Pdf and Image Link Checking
        if link_Check(link) == 1:

            if link not in visited_links:
                soup = establish_Connection(link)

                # Extract all the text from the webpage
                web_text = soup.get_text()

                # Option to download the text file
                if web_text is not None:

                    if utility == "Main Website Text Data":
                        fname = domain_name.capitalize() + "_Main_Website_Data.txt"
                        save_to_file(web_text, fname)

                        button_Print(web_text, "See Scraped Data")

                    else:
                        return web_text

                elif utility == "Main Website Text Data":
                    st.write("Website Has No Data!!")
                    return ""

                else:
                    return ""

                visited_links.append(link)
            else:
                return ""

    except:
        visited_links.append(link)
        if utility == "Main Website Text Data":
            st.write("Website does not have any Text Data!!")
        return ""


# Function 3
# Function for Getting Main Website Data along with Embedded Links Data
def main_website_text_embedded_link_text_Data(link):
    global visited_links
    web_text = []

    try:

        # For Pdf and Image Link Checking
        if link_Check(link) == 1:

            if link not in visited_links:
                # Adding Main website data
                web_text += main_website_text_Data(link)

                # Here we will directly use our functions instead of rewriting codes
                link = embedded_links(link)

                if link is not None:
                    for l in link:
                        web_text.append(main_website_text_Data(l))

                if web_text is not None and web_text != [""]:
                    if (
                        utility
                        == "Main Website Text Data along with Embedded Links Text Data"
                    ):
                        fname = (
                            domain_name.capitalize()
                            + "_Main_Website_Text_Data_Embedded_Links_Text_Data.txt"
                        )
                        save_to_file(web_text, fname)

                        # Button for the user to see data scraped without downloading
                        # Create a button that, when clicked, shows text
                        button_Print(web_text, "See Scraped Data")
                    else:
                        return web_text
                else:
                    st.write("Website has no Data!!")
                    return ""
            else:
                return ""

    except:
        visited_links.append(link)
        return ""


# Function 4
# Function for Getting Complete Website Data along with Embedded Links Data
# This also Fetches Data of Links embedded within the embedded links
def complete_text_data(link):
    try:

        # For Pdf and Image Link Checking
        if link_Check(link) == 1:

            complete_text = []

            main_website_text_Data(link)
            visited_links.append(link)

            links = embedded_links(link)

            if links is not None:
                for l in links:
                    complete_text.append(main_website_text_embedded_link_text_Data(l))

            if complete_text is not None:
                if utility == "Complete Website Text Data":
                    fname = domain_name.capitalize() + "_Complete_Website_Text_Data.txt"
                    save_to_file(complete_text, fname)
                    button_Print(complete_text, "See Scraped Data")
                else:
                    return ""

            else:
                st.write("Website has no Text Data!!")
                return ""

    except:
        st.write("An error occurred or the website has no data!!")
        return ""


# Function for Extracting Text from PDF File
# It will only extract english text not able to extract hindi text
def extract_text_from_pdf(url):
    try:
        if url not in visited_links:
            absolute_url = urljoin(link, url)
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(absolute_url, headers=headers, timeout=10)
            response.raise_for_status()

            # Validate PDF by checking Content-Type
            if (
                "application/pdf"
                not in response.headers.get("Content-Type", "").lower()
            ):
                st.write(f"URL does not point to a PDF file: {absolute_url}")
                visited_links.append(url)
                return ""

            pdf_content = BytesIO(response.content)
            pdf_reader = PyPDF2.PdfReader(pdf_content)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            visited_links.append(url)
            return text

    except Exception as e:
        st.write(f"Error extracting text from PDF ({url}): {e}")
        visited_links.append(url)
        return ""


# Function 5
# For Gettting Text From PDF Link
def PDF_link_data(link):
    try:

        pdf_Data = []

        # Storing Type of link
        link_type = link_Check(link)

        # For Pdf and Image Link Checking
        if link_type == "pdf":

            pdf_Data.append(extract_text_from_pdf(link))

            if pdf_Data is not None and pdf_Data != [""]:
                fname = domain_name.capitalize() + "_Link_PDF_Data.txt"
                save_to_file(pdf_Data, fname)
                button_Print(pdf_Data, "See Scraped Data")

            else:
                st.write("PDF File has no Data or it is Unreadable.")

        # For Image Link we will not do anything as it will already print that it is a image file
        elif link_type == "img":
            pass

        else:
            st.write("PDF is Unreadable or Link has no PDF File..")

    except:
        st.write("PDF is Unreadable or Link has no PDF File.")


# Function 6
# For Gettting Main Website PDF File Data along with embedded PDF File Data
def main_website_PDF_embedded_link_PDF_Data(link):
    global visited_links
    pdf_Data = []

    try:
        # For Pdf and Image Link Checking
        if link_Check(link) == 1:

            links = embedded_links(link)

            if links is not None:

                for l in links:
                    pdf_Data.append(extract_text_from_pdf(l))

        if pdf_Data is not None and pdf_Data != [""]:

            if utility == "Main Website PDF Data along with Embedded Links PDF Data":

                fname = (
                    domain_name.capitalize()
                    + "_Main_Website_PDF_Data_Embedded_Links_PDF_Data.txt"
                )
                save_to_file(pdf_Data, fname)

                button_Print(pdf_Data, "See Scraped Data")

            else:
                return pdf_Data

        else:
            if utility == "Main Website PDF Data along with Embedded Links PDF Data":
                st.write("PDF File has no Data or it is Unreadable.")
            return ""

    except:
        st.write("Website has no PDF Files Data.")


# Function 7
# Function for Getting Complete Website PDF Data along with Embedded Links Data
# This also Fetches Data of Links embedded within the embedded links
def complete_PDF_data(link):
    try:
        complete_text = []

        # For Pdf and Image Link Checking
        if link_Check(link) == 1:

            links = embedded_links(link)

            if links is not None:
                for l in links:
                    complete_text.append(main_website_PDF_embedded_link_PDF_Data(l))

        if complete_text is not None and complete_text != [""]:

            if utility == "Complete Website PDF Data":
                fname = domain_name.capitalize() + "_Complete_Website_PDF_Data.txt"
                save_to_file(complete_text, fname)
                button_Print(complete_text, "See Scraped Data")
            else:
                return complete_text

        else:
            st.write("PDF File has no Data or it is Unreadable.")
            return ""

    except:
        st.write("An error occurred or the website has no data!!")
        return ""


# Function 8
# Function for Getting Complete Website Text and PDF Data along with Embedded Links Data
# This also Fetches Text and PDF Data of Links embedded within the embedded links
def complete_text_pdf_Data(link):
    try:
        complete_text = []

        # For Pdf and Image Link Checking
        if link_Check(link) == 1:
            complete_text.append(complete_text_data(link))
            complete_text.append(complete_PDF_data(link))

        if complete_text is not None:
            fname = domain_name.capitalize() + "_Complete_Website_Text_PDF_Data.txt"
            save_to_file(complete_text, fname)
            button_Print(complete_text, "See Scraped Data")

        else:
            st.write("Website has no Text and PDF Data!!")

    except:
        st.write("An error occurred or the website has no data!!")


# Function for downloading PDF
def download_PDF(link, name, zip_filename):
    try:
        st.write(f"Attempting to download PDF: {link}")
        response = requests.get(link)
        temp = name

        # Save the PDF temporarily
        with open(temp, "wb") as f:
            f.write(response.content)

        # Check if the ZIP file exists; if not, create it
        if not os.path.exists(zip_filename):
            with zipfile.ZipFile(zip_filename, "w") as zip_file:
                pass  # Create an empty ZIP file

        # Get the current size of the ZIP file
        current_zip_size = os.path.getsize(zip_filename)

        # Check if adding the new PDF exceeds the maximum size
        if current_zip_size + os.path.getsize(temp) <= MAX_ZIP_FILE_SIZE:
            with zipfile.ZipFile(zip_filename, "a") as zip_file:
                zip_file.write(temp, arcname=name)
            st.write(f"Added {name} to {zip_filename}")
        else:
            st.write("Download limit reached. ZIP file is too large.")

        # Optionally, remove the temporary PDF file after adding to ZIP
        os.remove(temp)

    except Exception as e:
        st.write(f"Failed to download PDF: {e}")


# Button to Download Zip File which contains PDF Downloaded
def download_button_PDF():
    try:
        if os.path.exists(ZIP_PDF_FILENAME):
            with open(ZIP_PDF_FILENAME, "rb") as f:
                st.markdown("""
                    <div class="section-title">
                        <i class="fas fa-download section-icon"></i>
                        Download Ready
                    </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.download_button(
                        "Download PDF Archive",
                        f,
                        file_name=f"{domain_name.capitalize()}_PDFs.zip",
                        mime="application/zip",
                        help="Download all extracted PDF files as a ZIP archive"
                    )
                st.success("PDF files are ready for download")
        else:
            st.warning("No PDF files found on this website")
    except Exception as e:
        st.error(f"Error preparing download: {e}")


# Function 9
# Function for Getting Main Website PDF Data along with Embedded Links PDF Data
def main_download_PDF_Files(link):
    try:
        link_type = link_Check(link)

        if link_type == "pdf":
            name = link.split("/")[-1].replace(" ", "_")
            download_PDF(link, name, ZIP_PDF_FILENAME)

        elif link_type == "img":
            pass

        else:
            embed_links = embedded_links(link)
            if embed_links:
                for l in embed_links:
                    if l.lower().endswith(".pdf"):
                        name = l.split("/")[-1].replace(" ", "_")
                        download_PDF(l, name, ZIP_PDF_FILENAME)
    except Exception as e:
        st.write(f"An error occurred while downloading PDFs: {e}")


# Function 10
# Function for Downloading Complete Website PDF Data along with Embedded Links Data
# This also Fetches PDF Data of Links embedded within the embedded links
def complete_download_PDF_Files(link):
    try:
        global visited_links
        link_type = link_Check(link)

        if link_type == "pdf" and link not in visited_links:
            if link.startswith("../../"):
                link = link.replace("../../", "https://")
            name = link.split("/")[-1].replace(" ", "_")
            link = link.replace(" ", "%20")
            download_PDF(link, name, ZIP_PDF_FILENAME)
            visited_links.append(link)

        elif link_type == "img":
            pass

        elif link not in visited_links and not link.endswith("pdf"):
            embed_links = embedded_links(link)
            if embed_links:
                for l in embed_links:
                    if l.endswith("pdf"):
                        if l.startswith("../../"):
                            l = l.replace("../../", "https://")
                        l = l.replace(" ", "%20")
                        name = l.split("/")[-1].replace(" ", "_")
                        download_PDF(l, name, ZIP_PDF_FILENAME)
                        visited_links.append(l)
                    else:
                        main_download_PDF_Files(l)

    except Exception as e:
        st.write(f"An error occurred while downloading all PDFs: {e}")


# Function for downloading Image
def download_Image(link, name):
    try:
        response = requests.get(link)

        # Save image locally first
        with open(name, "wb") as f:
            f.write(response.content)

        # Check the size of the zip file before adding a new image
        if os.path.exists(ZIP_IMAGE_FILENAME):
            current_size = os.path.getsize(ZIP_IMAGE_FILENAME)
        else:
            current_size = 0

        # Only add image if the zip file size is under the limit
        if current_size + os.path.getsize(name) <= MAX_ZIP_FILE_SIZE:
            with zipfile.ZipFile(ZIP_IMAGE_FILENAME, "a") as zip_file:
                zip_file.write(name)

            # Optionally delete the image file after adding it to the zip file
            os.remove(name)
        else:
            print(f"Zip file size limit exceeded ({MAX_ZIP_FILE_SIZE} bytes).")
    except Exception as e:
        print(f"Error downloading image: {e}")


# Button to Download Zip File which contains Images Downloaded
def download_button_Image():
    try:
        if os.path.exists("Zip_File_Image.zip"):
            with open("Zip_File_Image.zip", "rb") as f:
                st.markdown("""
                    <div class="section-title">
                        <i class="fas fa-download section-icon"></i>
                        Download Ready
                    </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.download_button(
                        "Download Image Archive",
                        f,
                        file_name=f"{domain_name.capitalize()}_Images.zip",
                        mime="application/zip",
                        help="Download all extracted images as a ZIP archive"
                    )
                st.success("Image files are ready for download")
        else:
            st.warning("No image files found on this website")
    except Exception as e:
        st.error(f"Error preparing download: {e}")


# Function 11
# Function for Getting Main Website Image Data along with Embedded Links Image Data
def main_download_Image_Files(link):
    try:

        link_type = link_Check(link)
        if link_type == "img":
            name = link.split("/")[-1]
            name = name.replace(" ", "_")
            link = link.replace(" ", "%20")
            download_Image(link, name)

        # For Pdf Link it will print message
        elif link_type == "pdf":
            pass

        else:

            soup = establish_Connection(link)

            if soup is not None:
                # Find all the links on the webpage
                links = soup.find_all("img")

                # To Store Embedded link
                embed_link = []

                if links is not None:
                    # Iterating through the links
                    for link in links:
                        # Creating an object and storing links
                        src = link.get("src")

                        # To ensure we are scraping the link
                        if src is not None and not src.startswith("#"):
                            # Writing links to text file
                            embed_link.append(src)

                    if embed_link is not None and embed_link != []:
                        for l in embed_link:
                            if (
                                l.endswith("jpeg")
                                or l.endswith("jpg")
                                or l.endswith("png")
                                or l.endswith("svg")
                                or l.endswith("webp")
                            ):
                                name = l.split("/")[-1]
                                name = name.replace(" ", "_")
                                l = l.replace(" ", "%20")
                                download_Image(l, name)
    except:
        st.write("An Error Occured or Website has no Image Files.")


# Function 12
# Function for Downloading Complete Website Image Data along with Embedded Links Data
# This also Fetches Image Data of Links embedded within the embedded links
def complete_download_Image_Files(link):
    try:
        global visited_links

        link_type = link_Check(link)

        if link_type == "img" and link not in visited_links:
            name = link.split("/")[-1]
            name = name.replace(" ", "_")
            link = link.replace(" ", "%20")
            download_Image(link, name)

        # For Pdf Link it will print message
        elif link_type == "pdf":
            pass

        elif link not in visited_links and not link_type == "img":

            soup = establish_Connection(link)

            if soup is not None:
                # Find all the links on the webpage
                links = soup.find_all("img")

                if links is not None:
                    # To Store Embedded link
                    embed_link = []

                    # Iterating through the links
                    for link in links:
                        # Creating an object and storing links
                        src = link.get("src")

                        # To ensure we are scraping the link
                        if src is not None and not src.startswith("#"):
                            # Writing links to text file
                            embed_link.append(src)

                if embed_link is not None and embed_link != [""]:
                    for l in embed_link:
                        if link_Check(l) == "img":

                            name = l.split("/")[-1]
                            name = name.replace(" ", "_")
                            l = l.replace(" ", "%20")
                            download_Image(l, name)
                        else:
                            main_download_Image_Files(l)
        else:
            pass
    except:
        st.write("An Error Occured or Website has No Image Files.")


# Function to remove files after download button is clicked
def remove_files(fname):
    try:
        os.remove(fname)

    except:
        pass


def user_input():
    global link, domain_name  # Declare link and domain_name as global variables

    # Initialize variables
    link = ""
    domain_name = ""

    # Getting Input from User with professional styling
    try:
        link = st.text_input(
            "",
            placeholder="https://example.com",
            help="Enter a valid website URL to start scraping",
            label_visibility="collapsed"
        )

        if link and link.strip():
            # Parse the URL
            parsed_url = urlparse(link)
            
            if parsed_url.netloc:
                # Split the domain by dots and get the first part
                domain_parts = parsed_url.netloc.split(".")
                
                # Handle different domain formats
                if len(domain_parts) >= 2:
                    if domain_parts[0] == "www":
                        domain_name = domain_parts[1] if len(domain_parts) > 1 else domain_parts[0]
                    else:
                        domain_name = domain_parts[0]
                else:
                    domain_name = domain_parts[0] if domain_parts else "unknown"

                # Display domain info with professional formatting
                st.markdown(f"""
                    <div class="domain-display">
                        <i class="fas fa-server"></i> Domain: {domain_name.capitalize()}
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.error("Please provide a valid URL with proper domain format")
                return None, None

        return link, domain_name

    except Exception as e:
        st.error(f"URL parsing error: {str(e)}")
        return None, None


# Main Function for Code execution
def main(utility):

    # Selecting Function according to utility
    if utility == "Embedded Links":
        embedded_links(link)

    elif utility == "Main Website Text Data":
        main_website_text_Data(link)

    elif utility == "Complete Website Text Data":
        complete_text_data(link)

    elif utility == "Main Website Text Data along with Embedded Links Text Data":
        main_website_text_embedded_link_text_Data(link)

    elif utility == "Extract Text from PDF Link":
        PDF_link_data(link)

    elif utility == "Main Website PDF Data along with Embedded Links PDF Data":
        main_website_PDF_embedded_link_PDF_Data(link)

    elif utility == "Complete Website PDF Data":
        complete_PDF_data(link)

    elif utility == "Complete Website Text and PDF Data":
        complete_text_pdf_Data(link)

    elif utility == "Download PDF Files From Main Website":
        main_download_PDF_Files(link)
        download_button_PDF()
        fname = "Zip_File_PDF.zip"
        remove_files(fname)

    elif utility == "Download All PDF Files From Website":
        complete_download_PDF_Files(link)
        download_button_PDF()
        fname = "Zip_File_PDF.zip"
        remove_files(fname)

    elif utility == "Download Image Files From Main Website":
        main_download_Image_Files(link)
        download_button_Image()
        fname = "Zip_File_Image.zip"
        remove_files(fname)

    else:
        complete_download_Image_Files(link)
        download_button_Image()
        fname = "Zip_File_Image.zip"
        remove_files(fname)

    # Application closure section
    try:
        st.markdown("""
            <div style="border-top: 1px solid var(--border-color); margin-top: 3rem; padding-top: 2rem;">
                <div class="section-title" style="text-align: center;">
                    <i class="fas fa-power-off section-icon"></i>
                    Application Control
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("Close Application", help="Close the application and clear cache"):
                st.success("Application closed successfully")
                st.experimental_clear_cache()
                st.stop()

    except:
        pass


# Function to apply professional dark theme styling
def apply_professional_dark_theme():
    """
    Applies professional dark theme inspired by modern web applications
    """
    st.markdown(
        """
        <style>
            /* Import Professional Fonts */
            @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Poppins:wght@300;400;500;600;700;800&display=swap');
            @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');
            
            /* Root Variables */
            :root {
                --primary-bg: #0a0a0a;
                --secondary-bg: #111111;
                --card-bg: #1a1a1a;
                --border-color: #333333;
                --accent-color: #00d4ff;
                --accent-hover: #00b8e6;
                --text-primary: #ffffff;
                --text-secondary: #b3b3b3;
                --text-muted: #666666;
                --success-color: #00ff88;
                --warning-color: #ffaa00;
                --error-color: #ff4444;
                --shadow-light: rgba(0, 212, 255, 0.1);
                --shadow-heavy: rgba(0, 0, 0, 0.5);
            }
            
            /* Global Styling */
            .stApp {
                background: var(--primary-bg);
                color: var(--text-primary);
                font-family: 'Poppins', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            }
            
            /* Hide Streamlit Elements */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            .stDeployButton {visibility: hidden;}
            
            /* Main Container */
            .main {
                padding: 0;
                max-width: 100%;
            }
            
            .block-container {
                padding: 2rem 1rem;
                max-width: 1400px;
                margin: 0 auto;
            }
            
            /* Header Section */
            .header-section {
                background: linear-gradient(135deg, var(--secondary-bg) 0%, var(--card-bg) 100%);
                border: 1px solid var(--border-color);
                border-radius: 20px;
                padding: 3rem 2rem;
                margin-bottom: 2rem;
                text-align: center;
                position: relative;
                overflow: hidden;
            }
            
            .header-section::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 2px;
                background: linear-gradient(90deg, var(--accent-color), var(--success-color), var(--accent-color));
            }
            
            .main-title {
                font-family: 'Poppins', sans-serif;
                font-size: 3.5rem;
                font-weight: 800;
                color: var(--text-primary);
                margin-bottom: 2rem;
                letter-spacing: -0.02em;
                position: relative;
                padding-bottom: 1rem;
            }
            
            .main-title::after {
                content: '';
                position: absolute;
                bottom: 0;
                left: 50%;
                transform: translateX(-50%);
                width: 120px;
                height: 3px;
                background: linear-gradient(90deg, var(--accent-color), var(--success-color));
                border-radius: 2px;
            }
            
            .subtitle {
                font-size: 1.2rem;
                color: var(--text-secondary);
                font-weight: 400;
                line-height: 1.6;
                max-width: 900px;
                margin: 2.5rem auto 0;
                text-align: center;
                padding: 1.5rem 2rem 0;
                position: relative;
                display: block;
                left: 50%;
                transform: translateX(-50%);
            }
            
            /* Input Sections */
            .input-section {
                background: var(--card-bg);
                border: 1px solid var(--border-color);
                border-radius: 16px;
                padding: 2rem;
                margin-bottom: 2rem;
                box-shadow: 0 8px 24px var(--shadow-heavy);
            }
            
            .section-title {
                font-family: 'Poppins', sans-serif;
                font-size: 1.3rem;
                font-weight: 600;
                color: var(--text-primary);
                margin-bottom: 1rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
            }
            
            .section-icon {
                width: 20px;
                height: 20px;
                color: var(--accent-color);
            }
            
            /* Streamlit Input Overrides */
            .stTextInput > div > div > input {
                background: var(--secondary-bg) !important;
                border: 2px solid var(--border-color) !important;
                border-radius: 12px !important;
                padding: 1rem 1.5rem !important;
                font-size: 1rem !important;
                font-weight: 500 !important;
                color: var(--text-primary) !important;
                transition: all 0.3s ease !important;
                font-family: 'JetBrains Mono', monospace !important;
            }
            
            .stTextInput > div > div > input:focus {
                border-color: var(--accent-color) !important;
                box-shadow: 0 0 0 3px var(--shadow-light) !important;
                outline: none !important;
            }
            
            .stTextInput > div > div > input::placeholder {
                color: var(--text-muted) !important;
            }
            
            /* Select Box Styling */
            .stSelectbox > div > div > select {
                background: var(--secondary-bg) !important;
                border: 2px solid var(--border-color) !important;
                border-radius: 12px !important;
                padding: 1rem 1.5rem !important;
                font-size: 1rem !important;
                font-weight: 500 !important;
                color: var(--text-primary) !important;
                transition: all 0.3s ease !important;
            }
            
            .stSelectbox > div > div > select:focus {
                border-color: var(--accent-color) !important;
                box-shadow: 0 0 0 3px var(--shadow-light) !important;
                outline: none !important;
            }
            
            /* Button Styling */
            .stButton > button {
                background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-hover) 100%) !important;
                color: var(--primary-bg) !important;
                border: none !important;
                border-radius: 12px !important;
                padding: 0.875rem 2rem !important;
                font-size: 1rem !important;
                font-weight: 600 !important;
                font-family: 'Poppins', sans-serif !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 16px rgba(0, 212, 255, 0.3) !important;
                letter-spacing: 0.025em !important;
                position: relative !important;
                overflow: hidden !important;
            }
            
            .stButton > button:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 8px 24px rgba(0, 212, 255, 0.4) !important;
            }
            
            .stButton > button:active {
                transform: translateY(0) !important;
            }
            
            /* Download Button Styling */
            .stDownloadButton > button {
                background: linear-gradient(135deg, var(--success-color) 0%, #00cc77 100%) !important;
                color: var(--primary-bg) !important;
                border: none !important;
                border-radius: 12px !important;
                padding: 0.875rem 2rem !important;
                font-size: 1rem !important;
                font-weight: 600 !important;
                font-family: 'Poppins', sans-serif !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 16px rgba(0, 255, 136, 0.3) !important;
            }
            
            .stDownloadButton > button:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 8px 24px rgba(0, 255, 136, 0.4) !important;
            }
            
            /* Status Messages */
            .stSuccess {
                background: rgba(0, 255, 136, 0.1) !important;
                border: 1px solid var(--success-color) !important;
                border-radius: 12px !important;
                color: var(--success-color) !important;
            }
            
            .stError {
                background: rgba(255, 68, 68, 0.1) !important;
                border: 1px solid var(--error-color) !important;
                border-radius: 12px !important;
                color: var(--error-color) !important;
            }
            
            .stWarning {
                background: rgba(255, 170, 0, 0.1) !important;
                border: 1px solid var(--warning-color) !important;
                border-radius: 12px !important;
                color: var(--warning-color) !important;
            }
            
            .stInfo {
                background: rgba(0, 212, 255, 0.1) !important;
                border: 1px solid var(--accent-color) !important;
                border-radius: 12px !important;
                color: var(--accent-color) !important;
            }
            
            /* Feature Cards */
            .feature-card {
                background: var(--card-bg);
                border: 1px solid var(--border-color);
                border-radius: 16px;
                padding: 2rem;
                margin: 1rem 0;
                box-shadow: 0 4px 16px var(--shadow-heavy);
                transition: all 0.3s ease;
            }
            
            .feature-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 8px 32px var(--shadow-heavy);
                border-color: var(--accent-color);
            }
            
            .feature-title {
                font-family: 'Poppins', sans-serif;
                font-size: 1.2rem;
                font-weight: 600;
                color: var(--text-primary);
                margin-bottom: 1rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
            }
            
            .feature-list {
                list-style: none;
                padding: 0;
                margin: 0;
            }
            
            .feature-item {
                display: flex;
                align-items: center;
                gap: 0.75rem;
                padding: 0.5rem 0;
                color: var(--text-secondary);
                font-weight: 500;
            }
            
            .feature-item::before {
                content: '▶';
                color: var(--accent-color);
                font-size: 0.8rem;
            }
            
            /* Domain Display */
            .domain-display {
                background: linear-gradient(135deg, var(--accent-color), var(--success-color));
                color: var(--primary-bg);
                padding: 1rem 2rem;
                border-radius: 12px;
                margin: 1rem 0;
                text-align: center;
                font-weight: 600;
                font-family: 'JetBrains Mono', monospace;
                box-shadow: 0 4px 16px rgba(0, 212, 255, 0.3);
            }
            
            /* Results Section */
            .results-section {
                background: var(--card-bg);
                border: 1px solid var(--border-color);
                border-radius: 16px;
                padding: 2rem;
                margin-top: 2rem;
                box-shadow: 0 8px 24px var(--shadow-heavy);
            }
            
            /* Responsive Design */
            @media (max-width: 768px) {
                .header-section {
                    padding: 2rem 1rem;
                }
                
                .main-title {
                    font-size: 2.5rem;
                }
                
                .input-section {
                    padding: 1.5rem;
                }
                
                .feature-card {
                    padding: 1.5rem;
                }
            }
            
            /* Scrollbar Styling */
            ::-webkit-scrollbar {
                width: 8px;
            }
            
            ::-webkit-scrollbar-track {
                background: var(--secondary-bg);
            }
            
            ::-webkit-scrollbar-thumb {
                background: var(--border-color);
                border-radius: 4px;
            }
            
            ::-webkit-scrollbar-thumb:hover {
                background: var(--accent-color);
            }
            
            /* Professional Footer */
            .developer-footer {
                background: var(--card-bg);
                border: 1px solid var(--border-color);
                border-radius: 16px;
                padding: 1.5rem;
                margin-top: 3rem;
                text-align: center;
                box-shadow: 0 4px 16px var(--shadow-heavy);
                position: relative;
                overflow: hidden;
            }
            
            .developer-footer::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 1px;
                background: linear-gradient(90deg, transparent, var(--accent-color), transparent);
            }
            
            .developer-credit {
                font-family: 'JetBrains Mono', monospace;
                font-size: 0.9rem;
                font-weight: 500;
                color: var(--text-muted);
                letter-spacing: 0.5px;
                position: relative;
                display: inline-block;
            }
            
            .developer-name {
                color: var(--accent-color);
                font-weight: 600;
                font-family: 'Poppins', sans-serif;
                letter-spacing: 0.025em;
            }
            
            .developer-credit::before {
                content: '⚡';
                margin-right: 0.5rem;
                color: var(--success-color);
                font-size: 0.8rem;
            }
            
            .developer-credit::after {
                content: '';
                position: absolute;
                bottom: -3px;
                left: 50%;
                transform: translateX(-50%);
                width: 0;
                height: 1px;
                background: var(--accent-color);
                transition: width 0.3s ease;
            }
            
            .developer-footer:hover .developer-credit::after {
                width: 100%;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


# Running the main function
if __name__ == "__main__":

    # Setting the page title and layout
    st.set_page_config(
        page_title="WebScraper Pro | Professional Web Scraping Platform", 
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="collapsed"
    )

    # Apply professional dark theme
    apply_professional_dark_theme()

    # Header Section
    st.markdown('''
        <div class="header-section">
            <h1 class="main-title">WebScraper Pro</h1>
            <p class="subtitle">Professional web scraping platform for extracting text, images, and PDFs with enterprise-grade tools</p>
        </div>
    ''', unsafe_allow_html=True)

    # Main Content Layout
    col1, col2 = st.columns([2, 1], gap="large")
    
    with col1:
        # URL Input Section
        st.markdown('''
            <div class="input-section">
                <div class="section-title">
                    <i class="fas fa-globe section-icon"></i>
                    Website URL Configuration
                </div>
            </div>
        ''', unsafe_allow_html=True)
        
        # URL Input
        user_input()
        
        # Operation Selection Section
        st.markdown('''
            <div class="input-section">
                <div class="section-title">
                    <i class="fas fa-cogs section-icon"></i>
                    Scraping Operations
                </div>
            </div>
        ''', unsafe_allow_html=True)
        
        # Create organized operation categories
        operation_categories = {
            "Text Extraction": [
                "Embedded Links",
                "Main Website Text Data",
                "Main Website Text Data along with Embedded Links Text Data",
                "Complete Website Text Data",
            ],
            "PDF Processing": [
                "Extract Text from PDF Link",
                "Main Website PDF Data along with Embedded Links PDF Data",
                "Complete Website PDF Data",
                "Complete Website Text and PDF Data",
            ],
            "File Downloads": [
                "Download PDF Files From Main Website",
                "Download All PDF Files From Website",
                "Download Image Files From Main Website",
                "Download All Image Files From Website",
            ]
        }
        
        # Flatten all operations for selectbox
        all_operations = []
        for category, ops in operation_categories.items():
            all_operations.extend(ops)
        
        # Operation selection
        utility = st.selectbox(
            "Select scraping operation:",
            all_operations,
            help="Choose the type of web scraping operation you want to perform"
        )
    
    with col2:
        # Features Panel
        st.markdown("""
            <div class="feature-card">
                <div class="feature-title">
                    <i class="fas fa-rocket"></i>
                    Platform Features
                </div>
                <ul class="feature-list">
                    <li class="feature-item">Extract embedded links</li>
                    <li class="feature-item">Scrape text content</li>
                    <li class="feature-item">Process PDF files</li>
                    <li class="feature-item">Download images</li>
                    <li class="feature-item">Batch processing</li>
                    <li class="feature-item">Deep web crawling</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        # Status Panel
        st.markdown("""
            <div class="feature-card">
                <div class="feature-title">
                    <i class="fas fa-chart-line"></i>
                    Processing Status
                </div>
                <div class="feature-item">Ready for operation</div>
                <div class="feature-item">Waiting for URL input</div>
            </div>
        """, unsafe_allow_html=True)

    # Process the selected operation
    if 'link' in globals() and link and link.strip():
        st.markdown('''
            <div class="results-section">
                <div class="section-title">
                    <i class="fas fa-chart-bar section-icon"></i>
                    Processing Results
                </div>
            </div>
        ''', unsafe_allow_html=True)
        
        # Add processing indicator
        with st.spinner(f"Processing {utility}..."):
            main(utility)
    else:
        # Show startup message
        st.markdown("""
            <div class="results-section">
                <div class="section-title">
                    <i class="fas fa-info-circle section-icon"></i>
                    Getting Started
                </div>
                <p style="color: var(--text-secondary); text-align: center; padding: 2rem;">
                    Enter a website URL above to begin scraping operations.<br>
                    Once you provide a valid URL, select an operation and view results here.
                </p>
            </div>
        """, unsafe_allow_html=True)
    
    # Professional Developer Footer
    st.markdown("""
        <div class="developer-footer">
            <div class="developer-credit">
                Developed by <span class="developer-name">Harsha.P</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
