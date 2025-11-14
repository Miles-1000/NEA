from trading_ig import IGService
from trading_ig.config import config
import pprint

# Configure service
ig_service = IGService(config.username, config.password, config.api_key, config.acc_type)

# Create service
ig_service.create_session()

# Get market by previously determined EPIC and print result
market_details = ig_service.fetch_market_by_epic("IX.D.SPTRD.DAILY.IP")

desired_exposure = 100.0
offer_price = market_details['snapshot']['offer']

print(offer_price)

size = round(desired_exposure/offer_price, 4)

print(size)

resp = ig_service.create_open_position(
    currency_code='GBP',            # Currency the market is being bought in
    direction='BUY',                # BUY or SELL
    epic="IX.D.SPTRD.DAILY.IP",     # Epic for the S&P 500
    order_type='MARKET',            # MARKET (immediate) or other types (LIMIT, etc.)
    expiry='DFB',                   # expiry; 'DFB' is usually for daily-fund / standard indices — check market docs
    force_open='false',             # whether to force open an additional position
    guaranteed_stop='false',        # if you want a guaranteed stop (costs extra)
    size=0.001,                       # position size (units/lots) — check market details for meaning of '1.0'
    level=None,
    limit_distance=None,
    limit_level=None,
    quote_id=None,
    stop_level=None,
    stop_distance=None,
    trailing_stop=None,
    trailing_stop_increment=None
)

pprint.pprint(resp)