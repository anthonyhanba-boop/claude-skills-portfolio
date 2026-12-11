# Dropshipping unit-economics calculator.
# Example: .\profit-calc.ps1 -Price 39.99 -ProductCost 8.50 -ShippingCost 4.20
param(
    [Parameter(Mandatory = $true)][double]$Price,
    [Parameter(Mandatory = $true)][double]$ProductCost,
    [double]$ShippingCost = 0,
    [double]$PaymentFeePct = 2.9,
    [double]$PaymentFeeFixed = 0.30,
    [double]$RefundRatePct = 5,
    [double]$AppCostPerOrder = 0.50,
    [double]$TargetCPA = 0
)

$paymentFee = $Price * $PaymentFeePct / 100 + $PaymentFeeFixed
$landed = $ProductCost + $ShippingCost
# Expected cost of refunds: lose the sale price on refunded orders, product cost already spent.
$refundCost = $Price * $RefundRatePct / 100
$profitBeforeAds = $Price - $landed - $paymentFee - $AppCostPerOrder - $refundCost
$marginPct = if ($Price -gt 0) { $profitBeforeAds / $Price * 100 } else { 0 }
$markup = if ($landed -gt 0) { $Price / $landed } else { 0 }

"{0,-28} {1,10:N2}" -f "Sale price", $Price
"{0,-28} {1,10:N2}" -f "Landed cost (product+ship)", $landed
"{0,-28} {1,10:N2}" -f "Payment fees", $paymentFee
"{0,-28} {1,10:N2}" -f "Apps per order", $AppCostPerOrder
"{0,-28} {1,10:N2}" -f "Expected refund cost", $refundCost
"{0,-28} {1,10:N2}" -f "Profit before ads", $profitBeforeAds
"{0,-28} {1,9:N1}%" -f "Margin before ads", $marginPct
"{0,-28} {1,9:N2}x" -f "Markup on landed cost", $markup

if ($profitBeforeAds -le 0) {
    ""
    "VERDICT: loses money on every order even with free traffic. Raise price or find cheaper supply."
    return
}

$breakEvenRoas = $Price / $profitBeforeAds
"{0,-28} {1,10:N2}" -f "Break-even CPA", $profitBeforeAds
"{0,-28} {1,10:N2}" -f "Break-even ROAS", $breakEvenRoas

if ($TargetCPA -gt 0) {
    "{0,-28} {1,10:N2}" -f "Profit at target CPA", ($profitBeforeAds - $TargetCPA)
}

""
if ($markup -lt 3) { "WARNING: markup under 3x landed cost - thin for paid ads." }
if ($breakEvenRoas -le 2) { "VERDICT: healthy margin for paid ads." }
elseif ($breakEvenRoas -le 3) { "VERDICT: workable, but needs strong creatives or a higher AOV." }
else { "VERDICT: margin too thin for paid ads. Raise price, bundle, or drop it." }
