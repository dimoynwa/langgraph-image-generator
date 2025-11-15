from pathlib import Path
import streamlit as st
from PIL import Image
import requests
from io import BytesIO

API_BASE_URL = 'http://localhost:8000'

def init_session_state():
    """Initialize session state"""
    if 'show_result' not in st.session_state:
        st.session_state.show_result = False
    if 'api_response' not in st.session_state:
        st.session_state.api_response = None
    if 'is_loading' not in st.session_state:
        st.session_state.is_loading = False
    if 'loaded_images' not in st.session_state:
        st.session_state.loaded_images = {}

def generate_images(website_description: str, number_of_images: int):
    # return requests.get(f'{API_BASE_URL}/session/5fbde352-e322-494d-9e7d-b1e7c0f9e957').json()
    return requests.post(f'{API_BASE_URL}/session', json={
        'website_description': website_description,
        'number_of_images': number_of_images
    }).json()

def get_download_url(session_id, image_name):
    """Generate download URL for PNG version"""
    image_name = image_name.replace('.jpg', '.png')
    return f"{API_BASE_URL}/session/{session_id}/files/{image_name}"

def fetch_image_from_api(session_id, image_name):
    """
    Fetch image data from API
    Replace with your actual API endpoint
    """
    # Example URL construction - modify according to your API
    image_url = f"{API_BASE_URL}/session/{session_id}/files/{image_name}"
    
    try:
        response = requests.get(image_url, timeout=30)
        response.raise_for_status()
        
        # Load image from bytes
        image = Image.open(BytesIO(response.content))
        return {
            'image': image,
            'data': response.content,
            'success': True
        }
    except Exception as e:
        return {
            'image': None,
            'data': None,
            'success': False,
            'error': str(e)
        }

def reset_form():
    """Reset the form to show inputs again"""
    st.session_state.show_result = False
    st.session_state.api_response = None
    st.session_state.is_loading = False
    st.session_state.loaded_images = {}

def load_images_from_folder(session_id):
    """Load all .jpg images from Images/{session_id}/ folder"""
    images = []
    folder_path = Path('Images') / session_id
    
    if folder_path.exists() and folder_path.is_dir():
        # Get all .jpg files in the folder
        jpg_files = sorted(folder_path.glob('*.jpg'))
        
        for img_path in jpg_files:
            try:
                img = Image.open(img_path)
                images.append({
                    'image': img,
                    'filename': img_path.name,
                    'path': str(img_path)
                })
            except Exception as e:
                st.warning(f'Could not load image {img_path.name}: {str(e)}')
    else:
        st.error(f'Folder not found: {folder_path}')
    
    return images

def download_image_from_url(url, filename):
    """Download image from URL and return bytes for download button"""
    print(f'Downloading image for {filename}')
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.content
    except Exception as e:
        st.error(f"Error downloading image: {str(e)}")
        return None

def load_streamlit_ui():
    st.set_page_config(page_title='🤖 Website image generation', layout='wide')
    st.header('🤖 ' + 'Website image generation')
    
    init_session_state()

    if not st.session_state.show_result:
        website_description = st.text_input('Website description', 
                                            'a bakery websitespecializing in croissants')
        number_of_images = st.number_input('Number of images', min_value=2, max_value=15)

        if st.button('Generate Images', type='primary', disabled=st.session_state.is_loading):
            if website_description and number_of_images:
                st.session_state.is_loading = True
                with st.spinner('Generating... Please wait'):
                    try:
                        # Call the API
                        response = generate_images(website_description, number_of_images)
                        
                        # Store response and update state
                        st.session_state.api_response = response
                        st.session_state.show_result = True
                        st.session_state.is_loading = False
                        st.rerun()
                        
                    except Exception as e:
                        st.session_state.is_loading = False
                        st.error(f'Error calling API: {str(e)}')
            else:
                st.warning('Please fill in website description and number of images')
    else:
        st.success('Generation successful!')
        # Display session ID
        response_data = st.session_state.api_response
        st.subheader('Session Information')
        st.write(f"**Session ID:** {response_data.get('session_id', 'N/A')}")

        # Display the full JSON response in an expander
        with st.expander("View Full API Response"):
            st.json(response_data)
    
        session_id = response_data.get('session_id')
        image_list = response_data.get('images', [])

        if session_id and image_list:
            # Display the images
            st.subheader('Images:')
            # Display images in a grid (3 columns)
            cols_per_row = 3

            for i in range(0, len(image_list), cols_per_row):
                cols = st.columns(cols_per_row)

                for j in range(cols_per_row):
                    idx = i + j
                    if idx >= len(image_list):
                        continue
                    image_name = image_list[idx]
                    with cols[j]:
                        # Create a unique key for this image
                        img_key = f"{session_id}_{image_name}"
                        
                        # Check if image is already loaded
                        if img_key not in st.session_state.loaded_images:
                            # Show spinner while loading
                            with st.spinner(f"Loading {image_name}..."):
                                result = fetch_image_from_api(session_id, image_name)
                                st.session_state.loaded_images[img_key] = result
                        # Get the loaded image
                        img_result = st.session_state.loaded_images[img_key]
                        if img_result['success']:
                            # Display the image
                            st.image(
                                img_result['image'],
                                caption=image_name,
                                use_container_width=True
                            )
                            
                            # Download button
                            download_url = get_download_url(session_id, image_name)
                            png_filename = image_name.replace('.jpg', '.png')
                            try:
                                # Fetch PNG data for download
                                response = requests.get(download_url, timeout=30)
                                if response.status_code == 200:
                                    st.download_button(
                                        label="📥 Download PNG",
                                        data=response.content,
                                        file_name=png_filename,
                                        mime="image/png",
                                        key=f"download_{idx}",
                                        use_container_width=True
                                    )
                                else:
                                    st.error("Download not available")
                            except Exception as e:
                                st.error(f"Download error: {str(e)}")
                        else:
                            # Show error message
                            st.error(f"Failed to load {image_name}")
                            st.caption(f"Error: {img_result.get('error', 'Unknown error')}")

            # if image_list:
            #     # Display images in a grid (3 columns)
            #     cols_per_row = 3
                
            #     for i in range(0, len(image_list), cols_per_row):
            #         cols = st.columns(cols_per_row)
                    
            #         for j in range(cols_per_row):
            #             idx = i + j
            #             if idx < len(image_list):
            #                 with cols[j]:
            #                     st.image(
            #                         image_list[idx]['image'],
            #                         caption=image_list[idx]['filename'],
            #                         use_container_width=True
            #                     )

            #                     # Download
            #                     # Download button for each image
            #                     download_url = f"{API_BASE_URL}/session/{session_id}/files/{image_list[idx]['filename'].replace('.jpg', '')}"
                                
            #                     # Create download button with unique key
            #                     if st.button('📥 Download PNG', key=f'download_{idx}'):
            #                         with st.spinner("Downloading..."):
            #                             image_data = download_image_from_url(download_url, image_list[idx]['filename'])
            #                             if image_data:
            #                                 # Generate PNG filename
            #                                 png_filename = image_list[idx]['filename'].replace('.jpg', '.png')
                                            
            #                                 # Use st.download_button to trigger download
            #                                 st.download_button(
            #                                     label="💾 Save PNG",
            #                                     data=image_data,
            #                                     file_name=png_filename,
            #                                     mime="image/png",
            #                                     key=f"save_{idx}"
            #                                 )
            # else:
            #     st.info(f'No images found in Images/{session_id}/ folder')
        else:
            st.info("No images to display")

        # Button to start over
        st.divider()
        if st.button('Submit Another Request'):
            reset_form()
            st.rerun()
    