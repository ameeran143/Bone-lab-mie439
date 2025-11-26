# Bone Mechanics Lab Analysis Plan

This document outlines the step-by-step calculation procedures and values that will be used to analyze the reference bone data.

## 1. Constants & Dimensions

### Global Constants
*   **Support Span ($L$)**: 1.5 inches = **38.1 mm**
*   **Geometric Handling**:
    *   **Assumption**: The value labeled "Thickness" in the reference data is treated as the **Inner Diameter ($2r_i$)** to ensure physically possible geometry (since wall thickness > radius is impossible).

### Sample Dimensions
Calculated using values from `MIE439 Bone Lab Reference-Dimensions (Group 1 2024).txt`.

| Treatment | Outer Diameter ($2r_o$) | Inner Diameter ($2r_i$) | Outer Radius ($r_o$) | Inner Radius ($r_i$) |
| :--- | :--- | :--- | :--- | :--- |
| **Bleach** | 5.275 mm | 3.345 mm | 2.6375 mm | 1.6725 mm |
| **Vinegar** | 6.710 mm | 2.695 mm | 3.3550 mm | 1.3475 mm |
| **Water** | 5.215 mm | 3.375 mm | 2.6075 mm | 1.6875 mm |

## 2. Data Processing Steps

### Step A: Zeroing the Data
Raw data contains initial offsets. We will identify the start of the test for each sample:
1.  **Find Start Index**: Locate the point where Force ($P$) begins to consistently increase (indicating contact).
2.  **Offset**:
    *   $ \delta_{corrected} = x_{raw} - x_{start} $
    *   $ P_{corrected} = F_{raw} - F_{start} $
3.  **Filter**: Only data points after the start index are used for analysis.

## 3. Physics Formulas

We calculate Stress and Strain for every data point ($P, \delta$) using the derived beam theory equations for a hollow cylinder.

### 1. Bending Stress ($\sigma$)
Calculates the maximum stress at the outer surface of the bone at midspan.

$$ \sigma = \frac{P L r_o}{\pi (r_o^4 - r_i^4)} $$

*   **Variables**:
    *   $P$: Corrected Load (Newtons)
    *   $L$: Support Span (38.1 mm)
    *   $r_o$: Outer Radius (mm)
    *   $r_i$: Inner Radius (mm)
*   **Output Unit**: MPa ($N/mm^2$)

Note: The "Thickness" column in the reference data is interpreted as Inner Diameter ($2r_i$).

### 2. Bending Strain ($\epsilon$)
Calculates the maximum strain at the outer surface of the bone.

$$ \epsilon = \frac{12 r_o \delta}{L^2} $$

*   **Variables**:
    *   $r_o$: Outer Radius (mm)
    *   $\delta$: Corrected Midspan Deflection (mm)
    *   $L$: Support Span (38.1 mm)
*   **Output Unit**: mm/mm (dimensionless)

## 4. Material Property Extraction

Once Stress ($\sigma$) and Strain ($\epsilon$) arrays are generated:

### A. Young’s Modulus ($E$)
*   **Definition**: Stiffness of the material in the elastic region.
*   **Calculation**: Slope of the linear portion of the Stress-Strain curve.
*   **Method**: Linear regression on the initial linear segment of the data (approx. 10% - 40% of max load, or visual linear region).

### B. Yield Stress ($\sigma_{yield}$)
*   **Definition**: Stress at which the material transitions from elastic to plastic deformation.
*   **Calculation**: **0.2% Offset Method**.
*   **Method**:
    1.  Define an offset line: $ y = E(x - 0.002) $
    2.  Find the intersection of this line with the experimental Stress-Strain curve.

### C. Ultimate Tensile Stress (UTS)
*   **Definition**: Maximum stress sustained by the bone.
*   **Calculation**: $ \text{Max}(\sigma) $ from the calculated stress array.

### D. % Elongation
*   **Definition**: Strain at fracture expressed as a percentage.
*   **Calculation**: $ \epsilon_{failure} \times 100 $ (using the Strain at the final data point or UTS point depending on failure definition; typically max strain recorded).

### E. Toughness
*   **Definition**: Energy absorbed per unit volume before failure.
*   **Calculation**: Area under the Stress-Strain curve.
*   **Formula**:
    $$ \text{Toughness} = \int_{0}^{\epsilon_{failure}} \sigma \, d\epsilon $$
*   **Method**: Trapezoidal numerical integration of the Stress vs. Strain arrays.

