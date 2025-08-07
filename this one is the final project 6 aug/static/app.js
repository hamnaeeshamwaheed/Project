var username = null;
var password = null;
var date = null;
var movieID = null;
var type = null;
var seatNo = null;
var seatClass = null;
var movieTime = null;
var showID = null;
var startShowing = null;
var endShowing = null;
var showTime = null;
var showDate = null;
var priceID = null;
/*function login(){
	if(username === null){
		username = $("[name='username']")[0].value;
		password = $("[name='password']")[0].value;
	}
	var form = {
		'username' : username,
		'password' : password
	};
	$.ajax({
		type: 'POST',
		url: '/login',
		data: form,
		success: function(response){
			$('.module').html(response);
			$('.module').addClass('module-after-login');
			$('.login-header').addClass('after-login');
			$('#datepicker-cashier').pickadate({
				min : new Date(),
				formatSubmit: 'yyyy/mm/dd',
 				hiddenName: true,
 				onSet: function( event ) {
 					if ( event.select ) {
 						$('#datepicker-cashier').prop('disabled', true);
 						getMoviesShowingOnDate(this.get('select', 'yyyy/mm/dd' ));
 					}
 				}
			});
		}
	});
}*/
function login() {
    // Get username and password from input fields
    var username = $("[name='username']").val()?.trim();
    var password = $("[name='password']").val()?.trim();

    if (!username || !password) {
        $('#login_msg').text("Please enter both username and password.");
        return;
    }

    var form = {
        'username': username,
        'password': password
    };

    $.ajax({
        type: 'POST',
        url: '/login',
        data: form,
        success: function (response) {
            if (typeof response === 'string' && response.includes("Invalid")) {
                $('#login_msg').text("Invalid username or password.");
                return;
            }

            $('.module').html(response);
            $('.module').addClass('module-after-login');
            $('.login-header').addClass('after-login');

            // Enable datepicker on cashier page
            $('#datepicker-cashier').pickadate({
                min: new Date(),
                formatSubmit: 'yyyy/mm/dd',
                hiddenName: true,
                onSet: function (event) {
                    if (event.select) {
                        $('#datepicker-cashier').prop('disabled', true);
                        getMoviesShowingOnDate(this.get('select', 'yyyy/mm/dd'));
                    }
                }
            });
        },
        error: function () {
            $('#login_msg').text("Server error. Please try again.");
        }
    });
}

function signup() {
    var username = $('#new_username').val().trim();
    var email = $('#new_email').val().trim();
    var password = $('#new_password').val().trim();

    if (!username || !email || !password) {
        $('#signup_msg').text("Please fill all fields.");
        return;
    }

    $.post('/signup', {
        username: username,
        email: email,
        password: password
    }, function(response) {
        if (response.success) {
            $('input[name="username"]').val(username);
            $('input[name="password"]').val(password);
            $('#signupModal').modal('hide');
            login(); // auto-login
        } else {
            $('#signup_msg').text(response.message || "Signup failed.");
        }
    });
} 
function resetManagerLogin() {
    console.log("Resetting manager login form...");

    $.ajax({
        type: 'GET',
        url: '/manager',
        success: function(response) {
            $('.module').html(response);  
        },
        error: function(error) {
            console.log("Error loading manager page:", error);
        }
    });
}



// Functions for cashier
function getMoviesShowingOnDate(mdate){
	date = mdate;
	$.ajax({
		type: 'POST',
		url: '/getMoviesShowingOnDate',
		data: {'date' : date},
		success: function(response){
			$('#movies-on-date').html(response);
		}
	});
}
function selectMovie(movID, mtype){
	movieID = movID;
	type = mtype;
	$.ajax({
		type: 'POST',
		url: '/getTimings',
		data: {
			'date' : date,
			'movieID': movieID,
			'type' : type
		},
		success: function(response){
			$('#movies-on-date button').prop('disabled', true);
			$('#timings-for-movie').html(response);
		}
	});
}
document.addEventListener("DOMContentLoaded", function () {
    const resetBtn = document.getElementById("reset-cashier-btn");
    if (resetBtn) {
        resetBtn.onclick = null; // Remove any login()
        resetBtn.onclick = resetCashier; // Set the correct one
    }
});

function resetCashier() {
	console.log("resetCashier() was triggered!");

    // Add this to catch who is triggering login
    window.login = function() {
        console.error("🚨 login() was called even though it shouldn't be!");
    };

    // Rest of your resetCashier code...

	
    // Reset global variables
    seatNo = null;
    seatClass = null;
    showID = null;
    movieID = null;
    movieTime = null;
    type = null;
    priceID = null;
    date = null;

    // Clear result & hide customer form
    $('#booking-result').html('');
    $('#customer-info-form').hide();

    // Re-enable datepicker and reinitialize
    $('#datepicker-cashier').prop('disabled', false).val('');
    $('#datepicker-cashier').pickadate('picker').clear();

    // Clear movie, timing, seat areas
    $('#movies-on-date').html('');
    $('#timings-for-movie').html('');
    $('#available-seats').html('');
    $('#price-and-confirm').html('');
}


function selectTiming(mtime){
	movieTime = mtime;
	$.ajax({
		type: 'POST',
		url: '/getShowID',
		data: {
			'date' : date,
			'movieID': movieID,
			'type' : type,
			'time' : movieTime
		},
		success: function(response){
			$('#timings-for-movie button').prop('disabled', true);
			showID = response['showID'];
			getSeats();
		}
	});
}

function loadMovieDatesAndHighlight() {
    $.getJSON('/get_movie_dates', function(dates) {
        $('#datepicker').datepicker({
            dateFormat: 'yy-mm-dd',
            beforeShowDay: function(date) {
                let string = $.datepicker.formatDate('yy-mm-dd', date);
                if (dates.includes(string)) {
                    return [true, 'highlighted-date', 'Movie Available'];
                }
                return [true, '', ''];
            }
        });
    });
}

function getSeats(){
	$.ajax({
		type: 'POST',
		url: '/getAvailableSeats',
		data: {'showID' : showID},
		success: function(response){
			$('#available-seats').html(response);
		}
	});
}
function selectSeat(no, sclass){
	seatNo = no;
	seatClass = sclass;
	$('#seat-no').val(seatNo);
    $('#seat-class').val(seatClass);
    $('#show-id').val(showID); // This assumes showID is defined globally or passed in

    // Optional: Show the customer form if hidden
    $('#customer-info-form').show();
	$.ajax({
		

		type: 'POST',
		url: '/getPrice',
		data: {
			'showID' : showID,
			'seatClass' : seatClass
			},
		success: function(response){
			$('#price-and-confirm').html(response);
		}
	});
}
/*function confirmBooking(){
	$.ajax({
		type: 'POST',
		url: '/insertBooking',
		data: {
			'showID' : showID,
			'seatNo' : seatNo,
			'seatClass' : seatClass
			},
		success: function(response){
			$('#available-seats button').prop('disabled', true);
			$('#price-and-confirm').html(response);
		}
	});
}*/
console.log("✅ app.js loaded");

document.addEventListener("DOMContentLoaded", function () {
    console.log("✅ DOMContentLoaded");

    const form = document.getElementById("customer-info-form");
    console.log("✅ form element:", form);

    if (form) {
        form.addEventListener("submit", function (event) {
            event.preventDefault();
            confirmBooking(event); // Call your booking function
        });
        console.log("✅ Form listener attached");
    } else {
        console.warn("⚠️ Form not found on this page. Skipping form-related scripts.");
    }
});

function confirmBooking(event) {
	if (event && event.preventDefault){
    event.preventDefault();
	}
    console.log("✅ confirmBooking triggered");

    const customerName = $('#customerName').val();
    const customerEmail = $('#customerEmail').val();
    const customerPhone = $('#customerPhone').val();
    const showID = $('#show-id').val();
    const seatNo = $('#seat-no').val();
    const seatClass = $('#seat-class').val();

    console.log("Line 1 - customerName:", customerName);
    console.log("Line 2 - customerPhone:", customerPhone);
    console.log("Line 3 - showID:", showID);
    console.log("Line 4 - seatNo:", seatNo);
    console.log("Line 5 - seatClass:", seatClass);

    if (!customerName || !customerPhone) {
        alert("Please fill in customer name and contact.");
        return;
    }

    $.ajax({
        type: 'POST',
        url: '/insertBooking',
        data: {
            'showID': showID,
            'seatNo': seatNo,
            'seatClass': seatClass,
            'customerName': customerName,
            'customerEmail': customerEmail,
            'customerPhone': customerPhone,
        },
        success: function(response) {
            $('#available-seats button').prop('disabled', true);
            $('#price-and-confirm').html(response);
        },
        error: function(xhr, status, error) {
            console.error("AJAX error:", error);
            alert("Something went wrong. Please try again.");
        }
    });
}



// Functions for manager
function viewBookedTickets(){
	$('#options button').prop('disabled', true);
	$('#manager-dynamic-1').html('<input id="datepicker-manager-1" placeholder="Pick a date">');
	$('#datepicker-manager-1').pickadate({
				formatSubmit: 'yyyy/mm/dd',
 				hiddenName: true,
 				onSet: function( event ) {
 					if ( event.select ) {
 						$('#datepicker-manager-1').prop('disabled', true);
 						getShowsShowingOnDate(this.get('select', 'yyyy/mm/dd' ));
 					}
 				}
	});
}
function getShowsShowingOnDate(mdate){
	date = mdate;
	$.ajax({
		type: 'POST',
		url: '/getShowsShowingOnDate',
		data: {'date' : date},
		success: function(response){
			$('#manager-dynamic-2').html(response);
		}
	});
}
function selectShow(mshowID){
	showID = mshowID;
	$.ajax({
		type: 'POST',
		url: '/getBookedWithShowID',
		data: {'showID' : showID},
		success: function(response){
			$('#manager-dynamic-2 button').prop('disabled', true)
			$('#manager-dynamic-3').html(response);
		}
	});
}
function insertMovie(){
	$('#options button').prop('disabled', true);
	$.ajax({
		type: 'GET',
		url: '/fetchMovieInsertForm',
		success: function(response){
			$('#manager-dynamic-1').html(response);
			$('#datepicker-manager-2').pickadate({
				formatSubmit: 'yyyy/mm/dd',
 				hiddenName: true,
 				onSet: function( event ) {
 					if ( event.select ) {
 						startShowing = this.get('select', 'yyyy/mm/dd' );
 					}
 				}
			});
			$('#datepicker-manager-3').pickadate({
				formatSubmit: 'yyyy/mm/dd',
 				hiddenName: true,
 				onSet: function( event ) {
 					if ( event.select ) {
 						endShowing = this.get('select', 'yyyy/mm/dd' );
 					}
 				}
			});
		}
	});
}
function filledMovieForm(){
	availTypes = $('[name="movieTypes"]')[0].value.toUpperCase().trim();
	movieName = $('[name="movieName"]')[0].value;
	movieLang = $('[name="movieLang"]')[0].value;
	movieLen = $('[name="movieLen"]')[0].value;
	types = ($('[name="movieTypes"]')[0].value.toUpperCase().trim()).split(' ');
	atleastTypes = ['2D', '3D', '4DX'];
	allTypes = [undefined].concat(atleastTypes);
	if($('#datepicker-manager-2')[0].value == '' || $('#datepicker-manager-3')[0].value == '' ||
	movieName == '' || movieLang == '' || movieLen == '' || $('[name="movieTypes"]')[0].value == '')
		$('#manager-dynamic-2').html('<h5>Please Fill In All Fields</h5>');
	else if(!( atleastTypes.includes(types[0]) && allTypes.includes(types[1]) && allTypes.includes(types[2])) )
		$('#manager-dynamic-2').html('<h5>Invalid Format For Movie Types</h5>');
	else if(! $.isNumeric(movieLen))
		$('#manager-dynamic-2').html('<h5>Movie Length Needs To Be A Number</h5>');
	else if(Date.parse(startShowing) > Date.parse(endShowing))
		$('#manager-dynamic-2').html("<h5>Premiere Date Must Be Before/On Last Date In Theatres</h5>");
	else{
		movieLen = parseInt(movieLen, 10);
		$.ajax({
			type: 'POST',
			url: '/insertMovie',
			data: {
				'movieName' : movieName,
				'movieLen' : movieLen,
				'movieLang' : movieLang,
				'types' : availTypes,
				'startShowing' : startShowing,
				'endShowing' : endShowing
			},
			success: function(response){
				$('#manager-dynamic-2').html(response);
			}
		});
	}
}


function createShow(){
	$('#options button').prop('disabled', true);
	$('#manager-dynamic-1').html('<input id="datepicker-manager-3" placeholder="Pick a date"><input id="timepicker-manager-1" placeholder="Pick a time"><button onclick="getValidMovies()" class="btn-primary">Submit</button>');
	$('#datepicker-manager-3').pickadate({
				formatSubmit: 'yyyy/mm/dd',
 				hiddenName: true,
 				min: new Date(),
 				onSet: function( event ) {
 					if ( event.select ) {
 						showDate = this.get('select', 'yyyy/mm/dd' );
 					}
 				}
	});
	$('#timepicker-manager-1').pickatime({
				formatSubmit: 'HHi',
 				hiddenName: true,
 				interval: 15,
 				min: new Date(2000,1,1,8),
  				max: new Date(2000,1,1,22),
 				onSet: function( event ) {
 					if ( event.select ) {
 						showTime = parseInt(this.get('select', 'HHi' ), 10);
 					}
 				}
	});
}

function getValidMovies(){
	if($('#timepicker-manager-1')[0].value == '' || $('#datepicker-manager-3')[0].value == ''){
		$('#manager-dynamic-2').html('<h5>Please Fill In All Fields</h5>');
		return;
	}
	$('#manager-dynamic-1 input,#manager-dynamic-1 button').prop('disabled', true)
	$.ajax({
			type: 'POST',
			url: '/getValidMovies',
			data: {
				'showDate' : showDate
			},
			success: function(response){
				$('#manager-dynamic-2').html(response);
			}
		});
}
function selectShowMovie(movID,types){
	movieID = movID;
	$('#manager-dynamic-2 button').prop('disabled', true);
	$('#manager-dynamic-3').html('<h4>Select Movie Type For Show</h4>');
	types.split(' ').forEach(function(t) {
		t = t.trim().toUpperCase();
		if (["2D", "3D", "4DX"].includes(t)) {
			console.log("✅ Valid show type button:", t);
			$('#manager-dynamic-3').append('<button onclick="selectShowType('+("'"+t+"'")+')" class="btn btn-outline-primary m-1">'+t+'</button>');
		} else {
			console.warn("⚠️ Ignored invalid type:", t);
		}
	});
	
	
}
function selectShowType(t){
	type = t;
	$.ajax({
			type: 'POST',
			url: '/getHallsAvailable',
			data: {
				'showDate' : showDate,
				'showTime' : showTime,
				'movieID' : movieID
			},
			success: function(response){
				$('#manager-dynamic-3 button').prop('disabled', true);
				$('#manager-dynamic-4').html(response);
			}
		});
}


function selectShowHall(hall){
	$.ajax({
			type: 'POST',
			url: '/insertShow',
			data: {
				'hallID' : hall,
				'movieType' : type,
				'showDate' : showDate,
				'showTime' : showTime,
				'movieID' : movieID
			},
			success: function(response){
				$('#manager-dynamic-4 button').prop('disabled', true);
				$('#manager-dynamic-5').html(response);
			}
		});
}

function alterPricing(){
	$('#options button').prop('disabled', true);
	$.ajax({
			type: 'GET',
			url: '/getPriceList',
			success: function(response){
				$('#manager-dynamic-1').html(response);
			}
		});
}
function alterPrice(mpriceID){
	priceID = mpriceID;
	$('#manager-dynamic-1 button').prop('disabled', true);
	$('#manager-dynamic-2').html('<input type="number" name="new_price" placeholder="New price for Standard $"><button onclick="changePrice()" class="btn-info">Update</button>');
}
function changePrice(){
	newPrice = $('#manager-dynamic-2 input')[0].value;
	$.ajax({
			type: 'POST',
			url: '/setNewPrice',
			data: {
				'priceID' : priceID,
				'newPrice' : newPrice
			},
			success: function(response){
				$('#manager-dynamic-3').html(response);
			}
		});
}

