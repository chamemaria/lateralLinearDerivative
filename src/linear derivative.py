import pandas as pd
import numpy as np
import os

# Range of Applicability
LIMITS = {
    'L_B_min': 4.91, 'L_B_max': 8.80,
    'B_T_min': 2.30, 'B_T_max': 3.98,
    'T_L_min': 0.041, 'T_L_max': 0.083,
    'Cb_min': 0.55,  'Cb_max': 0.88
}

# Default Reference Values
DEFAULT_C_FRAME = 1  

def check_applicability(L, B, T, Cb):
    """
    Checks if the vessel dimensions fall within
    the geometric range of applicability.

    """
    try:
        l_b = L / B
        b_t = B / T
        t_l = T / L
        
        is_valid = (
            (LIMITS['L_B_min'] < l_b < LIMITS['L_B_max']) and
            (LIMITS['B_T_min'] < b_t < LIMITS['B_T_max']) and
            (LIMITS['T_L_min'] < t_l < LIMITS['T_L_max']) and
            (LIMITS['Cb_min'] < Cb < LIMITS['Cb_max'])
        )
        return is_valid, l_b, b_t, t_l
    except ZeroDivisionError:
        return False, 0.0, 0.0, 0.0

def analyze_draft_limits(L, B, current_T):
    """
    Analyzes the acceptable range for Draft (T) keeping L and B constant.
    This helps the user understand if the draft is the limiting factor.
    
    Constraints derived from:
    1. 2.30 < B/T < 3.98  =>  B/3.98 < T < B/2.30
    2. 0.041 < T/L < 0.083 => 0.041*L < T < 0.083*L
    """
    print("\n--- Draft (T) Analysis ---")
    
    # Constraint 1: Based on Beam (B/T ratio)
    t_max_by_bt = B / LIMITS['B_T_min']
    t_min_by_bt = B / LIMITS['B_T_max']
    
    # Constraint 2: Based on Length (T/L ratio)
    t_min_by_tl = LIMITS['T_L_min'] * L
    t_max_by_tl = LIMITS['T_L_max'] * L
    
    # The valid range is the intersection of both constraints
    valid_t_min = max(t_min_by_bt, t_min_by_tl)
    valid_t_max = min(t_max_by_bt, t_max_by_tl)
    
    print(f"Current Input Draft: {current_T:.2f} m")
    print(f"Limits imposed by Beam (B={B}m):   {t_min_by_bt:.2f} m < T < {t_max_by_bt:.2f} m")
    print(f"Limits imposed by Length (L={L}m): {t_min_by_tl:.2f} m < T < {t_max_by_tl:.2f} m")
    
    if valid_t_min < valid_t_max:
        print(f"\n>> DRAFT RANGE: [{valid_t_min:.2f} m - {valid_t_max:.2f} m]")
        
        if valid_t_min <= current_T <= valid_t_max:
             print(">> STATUS: Current draft is WITHIN the valid range.")
        else:
             print(">> STATUS: Current draft is OUTSIDE the valid range.")
             if current_T < valid_t_min:
                 print(f"   Suggestion: Increase draft by at least {valid_t_min - current_T:.2f} m")
             else:
                 print(f"   Suggestion: Decrease draft by at least {current_T - valid_t_max:.2f} m")



def Yv_Chame(L, B, T, Cb,
             l_bulb=0.0, b_bulb=0.0, h_bulb=0.0, l_wl=None, c_frame=DEFAULT_C_FRAME):
    """
    Applies the proposed formula.
    Includes optional parameters for bulbous bow and stern coefficients.
    - Classification (Blunt vs Slender) -> based on Cb.
      * Cb < 0.75: Slender
      * Cb >= 0.75: Blunt
    - Ship is assumed 'modern' by default for all calculations.
    Formulas:
        Y'v = 1.53 * (Cb * T/B - C_bow - C_stern) - (pi/2 * T/L)
    
    Coefficients:
        C_bow: Calculated from bulb dimensions if provided, else defaults based on hull shape.
        C_stern: Calculated from Lwl and C_frame if Lwl provided, else defaults to modern design
    
    """
    if Cb < 0.75:
        shape = 'slender'
    else:
        shape = 'blunt'
        
    # --- 2. Bow Coefficient (C_bow) ---
    if l_bulb > 0 and b_bulb > 0 and h_bulb > 0:
        # Exact calculation if dimensions are provided
        c_lb = l_bulb / L
        c_wb = b_bulb / B
        c_hb = h_bulb / T
        c_bow = np.sqrt(c_lb * c_wb * c_hb)
    else:
        # Assuming modern ships w/ bulbous bow.
        if shape == 'blunt':
            c_bow = 0.03   
        else:
            c_bow = 0.045  
            
    # --- 3. Stern Coefficient (C_stern) ---
    if l_wl is not None and l_wl > L:
        c_stern = c_frame * (T / L / (l_wl - L)**2)
    else:
        c_stern = 0.005

    # --- 4. Yv_chame ---  
    
    y_v_prime = 1.53 * (Cb * (T / B) - c_bow - c_stern) - (np.pi / 2.0) * (T / L)
    
    return y_v_prime, shape, c_bow, c_stern

def get_user_input():
    print("\n" + "="*40)
    print("VESSEL DATA ENTRY")
    print("="*40)
    
    def get_float(prompt_text, mandatory=True, default_val=None):
        while True:
            val = input(prompt_text)
            if not val and not mandatory:
                return default_val
            try:
                return float(val)
            except ValueError:
                print("   Error: Please enter a valid numeric value.")
    
    # --- Mandatory Inputs ---
    print("\n[MANDATORY INPUTS]")
    lpp = get_float("   Lpp (Length Between Perpendiculars) [m]: ")
    b   = get_float("   B   (Beam)                          [m]: ")
    t   = get_float("   T   (Draft)                         [m]: ")
    cb  = get_float("   Cb  (Block Coefficient)             [-]: ")
    
    # --- Optional Inputs ---
    print("\n[OPTIONAL INPUTS] (Press ENTER to use defaults)")
    
    print("   -- Bulbous Bow Dimensions --")
    l_bulb  = get_float("   Lbulbous [m] (Default 0.0 -> uses coeff): ", False, 0.0)
    b_bulb  = get_float("   Bbulbous [m] (Default 0.0 -> uses coeff): ", False, 0.0)
    h_bulb  = get_float("   Hbulbous [m] (Default 0.0 -> uses coeff): ", False, 0.0)
    
    print("   -- Stern Geometry --")
    l_wl    = get_float(f"   Lwl      [m]: ", False, None)
    c_frame = get_float(f"   Cframe* [-] (*Reference: Flat=0, U-shape=1, V-shape=0.9): ", False, DEFAULT_C_FRAME)
    
    return {
        'Lpp': lpp, 'B': b, 'T': t, 'Cb': cb,
        'Lbulbous': l_bulb, 'Bbulbous': b_bulb, 'Hbulbous': h_bulb,
        'Lwl': l_wl, 'Cframe': c_frame
    }

def main():
    print("\n--- Empirical Formula to predict linear sway velocity derivative (Y′v) ---")
    print("Method based on Chame et al., 2025")
    print("Check the file README on the repository")
    
    print("\nSelect input data:")
    print("1. User (data vessel)")
    print("2. Example")
    
    mode = input("\nEnter choice [1 or 2]: ")
    
    if mode == '1':
        # 1. Get Data
        data = get_user_input()
        
        # 2. Check Applicability
        is_valid, l_b, b_t, t_l = check_applicability(data['Lpp'], data['B'], data['T'], data['Cb'])
        
        print("\n" + "-"*40)
        print("          REPORT")
        print("-"*40)
        print(f"Geometric Check:   {'[PASSED]' if is_valid else '[FAILED]'}")
        print(f"  > L/B ratio: {l_b:.2f} \t(Limits: {LIMITS['L_B_min']} - {LIMITS['L_B_max']})")
        print(f"  > B/T ratio: {b_t:.2f} \t(Limits: {LIMITS['B_T_min']} - {LIMITS['B_T_max']})")
        print(f"  > T/L ratio: {t_l:.3f} \t(Limits: {LIMITS['T_L_min']} - {LIMITS['T_L_max']})")
        print(f"  > Cb:        {data['Cb']:.2f} \t(Limits: {LIMITS['Cb_min']} - {LIMITS['Cb_max']})")
       
        
        # 3. Draft Analysis
        analyze_draft_limits(data['Lpp'], data['B'], data['T'])
        
        # 4.  Y'v
        result, classified_shape, c_bow_used, c_stern_used = Yv_Chame(
            data['Lpp'], data['B'], data['T'], data['Cb'],
            data['Lbulbous'], data['Bbulbous'], data['Hbulbous'],
            data['Lwl'], data['Cframe']
        )
        print("\n" + "-"*40)
        print(f"COEFFICIENTS USED:")
        print(f"  > C_bow:   {c_bow_used:.4f}")
        print(f"  > C_stern: {c_stern_used:.4f}")
        print("-" * 20)
        print(f"CALCULATED Y'v:      {result:.6f}")
        print("-"*40)

    elif mode == '2':
        # Batch CSV Mode - For user provided 'data_sample.csv'
        csv_path = 'data/data_sample.csv'
        if not os.path.exists(csv_path):
             # Try local root
             csv_path = 'data_sample.csv'

        try:
            # Read CSV with semi-colon delimiter
            df = pd.read_csv(csv_path, sep=';')
            print(f"\nLoaded {len(df)} vessels from {csv_path}...")
        except FileNotFoundError:
            print(f"\nError: File '{csv_path}' not found.")
            return

        results = []
        for _, row in df.iterrows():
            try:
                # Mandatory Mapping
                ship_name = str(row['Vessel'])
                lpp = float(str(row['Lpp']).replace(',', '.'))
                b   = float(str(row['B']).replace(',', '.'))
                t   = float(str(row['T']).replace(',', '.'))
                cb  = float(str(row['Cb']).replace(',', '.'))
                
                # Optional Mapping (Handle NaN/Empty)
                l_wl = row['Lwl'] if pd.notna(row['Lwl']) else None
                if l_wl: l_wl = float(str(l_wl).replace(',', '.'))
                
                # Mapping Bulb Dimensions: Bl -> Lbulb, Bw -> Bbulb, Bz -> Hbulb
                l_bulb = row['Bl'] if pd.notna(row['Bl']) else 0.0
                if l_bulb: l_bulb = float(str(l_bulb).replace(',', '.'))
                
                b_bulb = row['Bw'] if pd.notna(row['Bw']) else 0.0
                if b_bulb: b_bulb = float(str(b_bulb).replace(',', '.'))
                
                h_bulb = row['Bz'] if pd.notna(row['Bz']) else 0.0
                if h_bulb: h_bulb = float(str(h_bulb).replace(',', '.'))

                # Applicability
                is_valid, _, _, _ = check_applicability(lpp, b, t, cb)
                
                # Y'v
                # Note: ship_shape and ship_age are None/Default (auto-classified inside Yv_Chame)
                val, classified_shape, c_bow_used, c_stern_used = Yv_Chame(
                    lpp, b, t, cb, 
                    l_bulb=l_bulb, b_bulb=b_bulb, h_bulb=h_bulb,
                    l_wl=l_wl, c_frame=DEFAULT_C_FRAME
                )

                results.append({
                    'Vessel': ship_name,
                    'Class': classified_shape,
                    'Applicable': 'Yes' if is_valid else 'No',
                    'Y\'v': round(val, 6),
                    'C_bow': round(c_bow_used, 4),
                    'C_stern': round(c_stern_used, 4)
                })
            except Exception as e:
                print(f"Skipping row due to error: {e}")
                continue
            
        res_df = pd.DataFrame(results)
        if not res_df.empty:
            print("\n--- BATCH RESULTS ---")
            print(res_df.to_string(index=False))
        else:
            print("Error")



if __name__ == "__main__":
    main()
