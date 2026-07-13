import requests
from bs4 import BeautifulSoup
import csv
from itertools import zip_longest
import re 
import os
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36"}     # agent header to mimic a browser request.
   
def price_check(price, target_price):    #price comparison with the target price.

    try:
        cprice = float(price.replace(',', ''))
        if cprice <= target_price:
            return True
        else:
            return False
    except ValueError:
        return False


def extract_data(url, headers=HEADERS):     # function to extract data.
    response = requests.get(url, headers=headers).content
    
    soup = BeautifulSoup(response, 'html.parser')
    data = soup.find_all('h2', {'class': "a-size-medium a-spacing-none a-color-base a-text-normal"})
    prices = soup.find_all('span', {'class': "a-price-whole"})
    imgs = soup.find_all('img', {'class': "s-image"})

    if not data and not prices:
        print("No matching divs found for class 'RG5Slk' or 'hZ3P6w DeU9vF'.")
    
    return data, prices, imgs


if __name__ == '__main__':            # the main block.
    url = (
        'https://www.amazon.in/s?k=mobile&crid=1TWR4LAL6N8RP&sprefix=mobile%2Caps%2C454&ref=nb_sb_noss_2'
    )
    print("the program is running successfully")

    target_price = float(input("Enter the price to filter the mobiles. (e.g., 10000): "))
    
    data, prices, imgs = extract_data(url)      # save the output of function.

    pattern = r"https://.*\.jpg"    # regex pattern to find the image.

    if not os.path.exists('images'):    # check if the 'images' directory exist. 
        os.makedirs('images')
        

    rows = []
    for name_el, price_el, img_el in zip_longest(data, prices, imgs, fillvalue=None):   # iterate over the extracted data, prices, and images using zip_longest.
        name = name_el.get_text(strip=True) if name_el is not None else ''
        price = price_el.get_text(strip=True) if price_el is not None else ''
        img = img_el.get('src') if img_el is not None else ''
        img_name = img.split('/')[-1].split('?')[0] if img else ''
        if re.findall(pattern, img):            # find the image URL matching the regex pattern.
            response = requests.get(url = img).content
            with open(f'images/{img_name}', 'wb') as f:     # write the image content to a file in the 'images' directory.
                f.write(response)

        """
        only target price mobiles will be saved in the CSV file.
          If the price is greater than the target price it's only print in cosole.
        """
        
           
        line = f"{name} - {price} - {img}"
        print(line)
        if  name and  price and  img and price_check(price, target_price):   # check if all values are present and the price is valid.
            rows.append([name, price, img])     #  append the extracted data to the rows list if all values are present.

    # write to CSV
    with open('results.csv', 'w', newline='', encoding='utf-8') as f:   # open a CSV file named 'results.csv' in write mode.
        writer = csv.writer(f)
        writer.writerow(['name', 'price', 'img'])
        writer.writerows(rows)