import cv2
import numpy as np

# Centralized configuration for easy tuning
DEFAULT_CONFIG = {
    'threshold_value': 65,         # Threshold for the grid/board area
    'block_threshold_value': 90,   # Threshold specifically for block detection
    'invert_grid': True,           # Whether to invert grid binarization for contour detection
    'invert_blocks': False,        # Whether to invert block binarization for contour detection
    'crop_offset_top': 0.21,        # If < 1, treated as ratio of total height
    'crop_offset_bottom': 0.18,     # If < 1, treated as ratio of total height
    'line_shift_from_bottom': 0.2, # If < 1, treated as ratio of cropped height
    'grid_size': 8,
    'cell_margin': 15,
    'cell_occupied_threshold': 127,
    'min_piece_area': 200,
    'min_child_area': 50,
    'grouping_kernel_size': 25     # NEW: Kernel size to bridge gaps between blocks
}

def extract_board_and_blocks(img, debug=False, config=None):
    if config is None:
        config = DEFAULT_CONFIG

    # 1. Grayscale conversion
    if len(img.shape) == 3:
        gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        debug_img = img.copy() if debug else None
    else:
        gray_img = img
        debug_img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if debug else None

    # 2. Crop
    height, width = gray_img.shape
    
    t_cfg = config['crop_offset_top']
    top_offset = int(height * t_cfg) if t_cfg < 1 else int(t_cfg)
    
    b_cfg = config['crop_offset_bottom']
    bottom_offset = int(height * b_cfg) if b_cfg < 1 else int(b_cfg)
    
    cropped_gray = gray_img[top_offset : height - bottom_offset, 0 : width]

    # 3. Define the split point
    crop_h, crop_w = cropped_gray.shape
    
    s_cfg = config['line_shift_from_bottom']
    shift_px = int(crop_h * s_cfg) if s_cfg < 1 else int(s_cfg)
    line_y = crop_h - shift_px

    if debug:
        # Draw crop lines
        cv2.line(debug_img, (0, top_offset), (width, top_offset), (0, 0, 255), 2)
        cv2.line(debug_img, (0, height - bottom_offset), (width, height - bottom_offset), (0, 0, 255), 2)
        # Draw split line
        cv2.line(debug_img, (0, top_offset + line_y), (width, top_offset + line_y), (255, 0, 0), 2)
        cv2.putText(debug_img, "Crop Top", (10, top_offset - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        cv2.putText(debug_img, "Crop Bottom", (10, height - bottom_offset + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        cv2.putText(debug_img, "Split Line", (10, top_offset + line_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

    # 4. Split and Binarize separately
    grid_gray = cropped_gray[0 : line_y, 0 : crop_w]
    pieces_gray = cropped_gray[line_y : crop_h, 0 : crop_w]

    _, grid_area = cv2.threshold(grid_gray, config['threshold_value'], 255, cv2.THRESH_BINARY)
    _, pieces_area = cv2.threshold(pieces_gray, config.get('block_threshold_value', config['threshold_value']), 255, cv2.THRESH_BINARY)

    # --- BOARD DETECTION (Unchanged) ---
    grid_size = config['grid_size']
    board_state = np.zeros((grid_size, grid_size), dtype=int)
    grid_color = cv2.cvtColor(grid_area, cv2.COLOR_GRAY2BGR) if debug else None
    
    grid_for_contours = cv2.bitwise_not(grid_area) if config.get('invert_grid', True) else grid_area
    contours_grid, _ = cv2.findContours(grid_for_contours, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if contours_grid:
        main_board = max(contours_grid, key=cv2.contourArea)
        bx, by, bw, bh = cv2.boundingRect(main_board)
        
        if debug:
            cv2.rectangle(grid_color, (bx, by), (bx + bw, by + bh), (0, 255, 0), 2)

        cell_w = bw // grid_size
        cell_h = bh // grid_size

        for row in range(grid_size):
            for col in range(grid_size):
                cell_start_x = bx + (col * cell_w)
                cell_start_y = by + (row * cell_h)
                
                cell_img = grid_area[cell_start_y : cell_start_y + cell_h, 
                                     cell_start_x : cell_start_x + cell_w]
                
                margin = config['cell_margin']
                if cell_img.shape[0] > 2*margin and cell_img.shape[1] > 2*margin:
                    center_pixels = cell_img[margin:-margin, margin:-margin]
                    is_occupied = np.mean(center_pixels) > config['cell_occupied_threshold']
                else:
                    is_occupied = False
                
                board_state[row][col] = 1 if is_occupied else 0
                
                if debug:
                    center_x = cell_start_x + (cell_w // 2)
                    center_y = cell_start_y + (cell_h // 2)
                    if is_occupied:
                        cv2.circle(grid_color, (center_x, center_y), 12, (255, 0, 0), -1)
                    else:
                        cv2.circle(grid_color, (center_x, center_y), 4, (100, 100, 100), -1)

    # --- PIECE DETECTION (Updated) ---
    pieces_matrices = []
    pieces_color = cv2.cvtColor(pieces_area, cv2.COLOR_GRAY2BGR) if debug else None
    
    pieces_for_contours = cv2.bitwise_not(pieces_area) if config.get('invert_blocks', True) else pieces_area
    
    # 1. Apply Morphological Closing to group separated blocks into cohesive pieces
    kernel_size = config.get('grouping_kernel_size', 25)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_size, kernel_size))
    grouped_pieces = cv2.morphologyEx(pieces_for_contours, cv2.MORPH_CLOSE, kernel)

    # 2. Find contours on the fused image to identify the 3 overarching pieces
    contours_pieces, _ = cv2.findContours(grouped_pieces, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    pieces_data = []
    for cnt in contours_pieces:
        if cv2.contourArea(cnt) > config['min_piece_area']:
            g_px, g_py, g_pw, g_ph = cv2.boundingRect(cnt)

            # 3. Create a cropped Region of Interest (ROI) from the *original* un-fused image
            pad = 5 # Padding so we don't accidentally cut off the edges of sub-blocks
            roi_y1 = max(0, g_py - pad)
            roi_y2 = min(pieces_for_contours.shape[0], g_py + g_ph + pad)
            roi_x1 = max(0, g_px - pad)
            roi_x2 = min(pieces_for_contours.shape[1], g_px + g_pw + pad)
            
            piece_roi = pieces_for_contours[roi_y1:roi_y2, roi_x1:roi_x2]

            # 4. Find the individual blocks (children) within this specific piece's ROI
            sub_contours, _ = cv2.findContours(piece_roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            children = []
            for sub_cnt in sub_contours:
                if cv2.contourArea(sub_cnt) > config['min_child_area']:
                    cx, cy, cw, ch = cv2.boundingRect(sub_cnt)
                    # Convert the coordinates from ROI-relative back to full-image coordinates
                    global_cx = roi_x1 + cx
                    global_cy = roi_y1 + cy
                    children.append((global_cx, global_cy, cw, ch))
            
            if children:
                # 5. Calculate a perfectly tight bounding box based strictly on the children
                min_x = min([c[0] for c in children])
                min_y = min([c[1] for c in children])
                max_x = max([c[0] + c[2] for c in children])
                max_y = max([c[1] + c[3] for c in children])
                
                tight_w = max_x - min_x
                tight_h = max_y - min_y

                pieces_data.append({
                    'box': (min_x, min_y, tight_w, tight_h),
                    'children': children
                })
                
    # Sort pieces from left to right
    pieces_data = sorted(pieces_data, key=lambda p: p['box'][0])
    
    # Generate the numpy matrices
    for i, piece in enumerate(pieces_data):
        px, py, pw, ph = piece['box']
        children = piece['children']
        
        if debug:
            # Draw the bounding box for the whole piece
            cv2.rectangle(pieces_color, (px, py), (px + pw, py + ph), (0, 0, 255), 2)
            cv2.putText(pieces_color, f"Piece {i+1}", (px, py - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    
        if len(children) > 0:
            unit_w = np.median([c[2] for c in children])
            unit_h = np.median([c[3] for c in children])
            
            rows = max(1, int(round(ph / unit_h)))
            cols = max(1, int(round(pw / unit_w)))
            
            shape_matrix = np.zeros((rows, cols), dtype=int)
            for (cx, cy, cw, ch) in children:
                if debug:
                    # Draw boxes around the sub-blocks for visualization
                    cv2.rectangle(pieces_color, (cx, cy), (cx + cw, cy + ch), (0, 255, 0), 1)

                center_x = (cx + cw / 2.0) - px
                center_y = (cy + ch / 2.0) - py
                grid_x = int(center_x // unit_w)
                grid_y = int(center_y // unit_h)
                
                if 0 <= grid_y < rows and 0 <= grid_x < cols:
                    shape_matrix[grid_y][grid_x] = 1
            
            pieces_matrices.append(shape_matrix)

    if debug:
        cv2.imshow('1. Crop and Split', debug_img)
        cv2.imshow('2. Plotted Grid', grid_color)
        cv2.imshow('3. Detected Pieces', pieces_color)
        print(f"Success! Extracted {len(pieces_matrices)} block(s).")
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return board_state, pieces_matrices

if __name__ == "__main__":
    test_image_path = 'screenshot.png'
    image = cv2.imread(test_image_path)
    
    if image is None:
        print(f"Error: Could not load image at {test_image_path}")
    else:
        print(f"Processing {test_image_path}...")
        
        board, blocks = extract_board_and_blocks(image, debug=True)
        
        print("\n--- Board State ---")
        print(board)
        
        for i, block in enumerate(blocks):
            print(f"\n--- Piece {i+1} Shape ---")
            for row in block:
                print(list(row))
