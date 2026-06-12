$ErrorActionPreference = 'Stop'
$Failures = @()

function Invoke-Api {
  param(
    [string]$Method,
    [string]$Url,
    $Body = $null,
    $Headers = $null
  )
  try {
    if ($Body -ne $null) {
      $json = $Body | ConvertTo-Json -Depth 6
      $resp = Invoke-RestMethod -Method $Method -Uri $Url -Headers $Headers -ContentType 'application/json' -Body $json
    } else {
      $resp = Invoke-RestMethod -Method $Method -Uri $Url -Headers $Headers
    }
    Write-Output "OK $Method $Url"
    return $resp
  } catch {
    $status = 'ERR'
    $bodyText = ''
    if ($_.Exception.Response) {
      $status = [int]$_.Exception.Response.StatusCode
      try {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $bodyText = $reader.ReadToEnd()
      } catch { }
    }
    Write-Output "FAIL $Method $Url status=$status body=$bodyText"
    $global:Failures += "$Method $Url"
    return $null
  }
}

# Login user-service
$login = Invoke-Api -Method 'POST' -Url 'http://localhost:8001/api/users/login' -Body @{ email='admin@example.com'; password='Admin@123456' }
if (-not $login -or -not $login.access) {
  Write-Output 'Login failed; aborting.'
  exit 1
}
$token = $login.access
$AuthHeader = @{ Authorization = "Bearer $token" }

$base = 'http://localhost:8002/api/products'

# Categories
Invoke-Api -Method 'GET' -Url "$base/categories"
$cat = Invoke-Api -Method 'POST' -Url "$base/categories" -Headers $AuthHeader -Body @{ name='Dien thoai'; slug='dien-thoai'; is_active=$true }
if (-not $cat) { exit 1 }
$catId = $cat.id
Invoke-Api -Method 'GET' -Url "$base/categories/$catId"
Invoke-Api -Method 'PATCH' -Url "$base/categories/$catId" -Headers $AuthHeader -Body @{ name='Dien thoai update' }
Invoke-Api -Method 'DELETE' -Url "$base/categories/$catId" -Headers $AuthHeader
Invoke-Api -Method 'GET' -Url "$base/categories?include_inactive=true" -Headers $AuthHeader

function Test-ProductType {
  param(
    [string]$Type,
    [hashtable]$CreateBody,
    [hashtable]$PatchBody
  )
  Invoke-Api -Method 'GET' -Url "$base/$Type"
  $created = Invoke-Api -Method 'POST' -Url "$base/$Type" -Headers $AuthHeader -Body $CreateBody
  if (-not $created) { return }
  $pid = $created.id
  Invoke-Api -Method 'GET' -Url "$base/$Type/$pid"
  Invoke-Api -Method 'PATCH' -Url "$base/$Type/$pid" -Headers $AuthHeader -Body $PatchBody

  # Images
  Invoke-Api -Method 'GET' -Url "$base/$Type/$pid/images"
  $img = Invoke-Api -Method 'POST' -Url "$base/$Type/$pid/images" -Headers $AuthHeader -Body @{ image_url='https://cdn.example.com/extra.jpg'; alt_text='Extra'; is_primary=$false; sort_order=3 }
  if ($img) {
    $imgId = $img.id
    Invoke-Api -Method 'PATCH' -Url "$base/$Type/images/$imgId" -Headers $AuthHeader -Body @{ alt_text='Extra updated'; is_primary=$true }
    Invoke-Api -Method 'POST' -Url "$base/$Type/images/$imgId/set-primary" -Headers $AuthHeader
    Invoke-Api -Method 'DELETE' -Url "$base/$Type/images/$imgId" -Headers $AuthHeader
  }

  Invoke-Api -Method 'DELETE' -Url "$base/$Type/$pid" -Headers $AuthHeader
}

Test-ProductType -Type 'fashion' -CreateBody @{
  name='Ao thun nam basic';
  slug='ao-thun-nam-basic';
  category=$catId;
  description='Ao thun cotton basic';
  price='199000.00';
  stock_quantity=100;
  is_active=$true;
  brand='Uniqlo';
  material='Cotton';
  color='White';
  size='M';
  gender='MEN';
  season='ALL_SEASON';
  care_instruction='Giat may o nhiet do thuong';
  images=@(
    @{ image_url='https://cdn.example.com/fashion-1.jpg'; alt_text='Ao thun mat truoc'; is_primary=$true; sort_order=1 },
    @{ image_url='https://cdn.example.com/fashion-2.jpg'; alt_text='Ao thun mat sau'; is_primary=$false; sort_order=2 }
  )
} -PatchBody @{ price='179000.00'; stock_quantity=120 }

Test-ProductType -Type 'electronics' -CreateBody @{
  name='iPhone 15';
  slug='iphone-15';
  category=$catId;
  description='Apple iPhone 15';
  price='19990000.00';
  stock_quantity=20;
  is_active=$true;
  brand='Apple';
  model_name='iPhone 15';
  warranty_months=12;
  origin='China';
  power='';
  voltage='';
  technical_specs='RAM 6GB, storage 128GB, screen 6.1 inch';
  connectivity='5G, WiFi, Bluetooth';
  weight_grams=171;
  images=@(
    @{ image_url='https://cdn.example.com/iphone-front.jpg'; alt_text='iPhone 15 mat truoc'; is_primary=$true; sort_order=1 },
    @{ image_url='https://cdn.example.com/iphone-back.jpg'; alt_text='iPhone 15 mat sau'; is_primary=$false; sort_order=2 }
  )
} -PatchBody @{ price='18990000.00'; stock_quantity=15 }

Test-ProductType -Type 'books' -CreateBody @{
  name='Clean Code';
  slug='clean-code';
  category=$catId;
  description='A Handbook of Agile Software Craftsmanship';
  price='450000.00';
  stock_quantity=50;
  is_active=$true;
  author='Robert C. Martin';
  publisher='Prentice Hall';
  isbn='9780132350884';
  language='English';
  number_of_pages=464;
  publication_date='2008-08-01';
  cover_type='PAPERBACK';
  genre='Programming';
  images=@(
    @{ image_url='https://cdn.example.com/clean-code-cover.jpg'; alt_text='Clean Code cover'; is_primary=$true; sort_order=1 }
  )
} -PatchBody @{ price='400000.00'; stock_quantity=45 }

Test-ProductType -Type 'beauty' -CreateBody @{
  name='Sua rua mat diu nhe';
  slug='sua-rua-mat-diu-nhe';
  category=$catId;
  description='Sua rua mat cho da nhay cam';
  price='129000.00';
  stock_quantity=80;
  is_active=$true;
  brand='Cetaphil';
  volume='125ml';
  skin_type='Sensitive';
  ingredients='Aqua, glycerin';
  usage_instruction='Dung sang va toi';
  expiry_date='2027-12-31';
  origin='Canada';
  images=@(
    @{ image_url='https://cdn.example.com/cleanser.jpg'; alt_text='Sua rua mat'; is_primary=$true; sort_order=1 }
  )
} -PatchBody @{ price='119000.00'; stock_quantity=70 }

if ($Failures.Count -gt 0) {
  Write-Output "FAILED ENDPOINTS:";
  $Failures | ForEach-Object { Write-Output $_ }
  exit 1
}

Write-Output 'All product-service API tests passed.'
