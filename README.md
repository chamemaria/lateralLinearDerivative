# Empirical Formula to predict linear sway velocity derivative (Y′V ) 

This repository contains the supplementary material and Python implementation for the method proposed by Chame et al., 2025. 

The script demonstrates how to apply the proposed formula to estimate the lateral velocity linear derivative for merchant vessels. It also includes a validation step checking the vessel's geometry against the Range of Applicability, in which the formula was derived.

## Constraints and Recommendations

To apply the proposed formula, the vessel must first satisfy the following geometric criteria:
- 4.91 < L/B < 8.80
- 2.30 < B/T < 3.98
- 0.041 < T/L < 0.083
- 0.55 < Cb < 0.88

Even if a ship falls within the geometric criteria above, the following operational and modeling restrictions are advised:

1. Loading Condition: The formula should be applied with caution in ballast conditions, given that the majority of the database employed was composed of loaded hull data.

2. Ship Type Extension: While derived specifically from tankers and container ships, the method can be extended to general cargo vessels and bulk carriers with caution, due to their similar hull characteristics.

3. Flow restrictions: The static drift tests were performed at a low-speed regime (Fr < 0.2) and deep-water conditions; the formula is strictly valid under these specific conditions.

4. Appendages: The linear derivative in the present research was obtained for a bare hull. This differs from some mathematical models where the lateral velocity derivative implicitly accounts for the rudder and propeller. Users must account for this distinction.

5. Linearity and Drift Angle: The regression model is built on the premise of small angles to guarantee linearity (as discussed in Section 4). Consequently, the formula will reasonably represent the linear counterpart of the lateral force (Note: In the in-house mathematical model used herein, the non-linear component of the lateral force is treated separately based on cross-flow drag theory). Therefore, the validity threshold for this linear formulation is estimated at 10 degrees for blunt bodies and 8 degrees for slender hulls.

6. Hull Form Parameterization: The formulation is designed to accommodate varying levels of input data detail. Specifically:

   - Bulbous Bow: While the inclusion of specific bulb dimensions yields a more precise hydrodynamic description, the user may resort to suggested reference values for three bulbous bow types if detailed data is lacking.

   - Stern Profile: The afterbody geometry can be characterized through a simple visual assessment of the stern type (distinguishing between U-shaped or V-shaped sections). Alternatively, if this specific information is unavailable, the formulation remains robust through the use of standard reference values for the stern coefficient (C_stern) based on the design of the hull (old or modern).

## Example

The examples provided in data/pianc_sample.csv are based on the PIANC MarCom WG 235 Report (Appendix A) reference database.

## Features

- Applicability Check: automatically validates if L/B, B/T, T/L, and Cb are within the model's valid range.

- Inputs:
    Mandatory:  Lpp, B, T, Cb
    Optional:   Lbulbous, Bbulbous, Hbulbous, Lwl, Cframe*
      		(*Default reference values used if not provided)

- Default Parameters: if specific hull form coefficients (C_stern, C_bow) are unknown, the script adopts suggested reference values (as mentioned in the paper).

## Usage

1. Install dependencies:
   bash
   pip install -r requirements.txt
