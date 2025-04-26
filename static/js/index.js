//console.log("BONJOUR JS");

function obtenircrsftoken() {
    return document.querySelector("[name=crsfmiddlewaretoken]").value
}

var barre_reponse = document.querySelector('.barre-reponse')
var p_conver = document.querySelectorAll(".p-conver") //titres des discussions
var p_conver_first = document.querySelector(".p-conver:first-of-type")
//console.log(p_conver_first)
p_conver_first.style.backgroundColor = "#6b6ce9"


function apparaitcompte() {
    const barreProfil = document.querySelector(".barreprofil");
    barreProfil.classList.toggle("active");

    document.addEventListener("click", (event) => {
        if (!barreProfil.contains(event.target) && event.target.id !== "btn-profil") {
            barreProfil.classList.remove("active");
        }


    });





}


const barrereponse = document.querySelector('.barre-reponse')

function apparaitnav() {
    const btn = document.querySelector('#btn-nav')

    barrereponse.classList.toggle("active")

    document.addEventListener("click", (event) => {
        if (!barrereponse.contains(event.target) && event.target.id !== "btn-nav") {
            barrereponse.classList.remove("active");
        }
    });


    //clic sur chaque titre
    // p_conver.forEach(function(conv){
    //     conv.addEventListener("click",()=>{

    //             barrereponse.classList.remove("active");
    //             p_conver.forEach(elements=>elements.style.backgroundColor="")
    //             conv.style.backgroundColor="#6b6ce9"

    //     })
    //    })


    const button_new_discuss = document.querySelector(".titre-button")

    button_new_discuss.addEventListener("click", () => {
        barrereponse.classList.remove("active")
    })


}



//pour ecrire
const button = document.querySelector("#button");






// S'assurer que le DOM est complètement chargé avant d'exécuter le script
document.addEventListener('DOMContentLoaded', function () {
    var questions = document.querySelectorAll('[id^="quest"]'); // Sélectionner les éléments avec id commençant par "quest"

    questions.forEach(function (question) {
        //console.log(question.textContent); // Afficher le contenu de chaque question dans la console
    });



    //parler

});




const zoneaudio = document.querySelector(".zoneaudio")
const buttonaudio = document.querySelector(".button2") //button pour acceder a la zone audio
const croix = document.querySelector(".i10")
const boutton_valider = document.querySelector(".i9") //button d'ecoute audio
const etat_audio = document.querySelector('#etat-audio') //etat de l'audio
const reponses = document.querySelectorAll("#resp") //reponses
const form = document.querySelector(".form-parler")
var inputHidden = document.querySelector("#hidden")
var btn_nav=document.querySelector("#btn-nav")

var btn_message=document.querySelector("#button")

btn_nav.disabled=true
//console.log(btn_nav)
btn_nav.style.backgroundColor="#cccccc"





//var index=reponses.length-1;

//console.log(zoneaudio)

buttonaudio.addEventListener('click', () => {
    zoneaudio.classList.add("zone_audioapparait")


    croix.addEventListener('click', () => {
        window.speechSynthesis.cancel();//arret de la lecture
        zoneaudio.classList.remove("zone_audioapparait")
    })
})






//parler (epeller les reponses)
function speak(reponses) {
    const synthese = window.speechSynthesis;
    const parle = new SpeechSynthesisUtterance(reponses);

    function definirVoix() {
        const voix = synthese.getVoices();
        const voixGoogle = voix.find(voice => voice.name.includes("French"));

        if (voixGoogle) {
            parle.voice = voixGoogle; // Définir la voix
            parle.rate = 1.0;  // Ajuster la vitesse (1.0 = normal)
            parle.pitch = 1.0; // Ajuster la tonalité
            parle.volume = 1.0; // Volume max
            synthese.speak(parle); // Lancer la synthèse vocale
        } else {
            console.error("Erreur : Aucune voix française trouvée !");
        }
    }

    // Charger les voix correctement
    if (synthese.getVoices().length > 0) {
        definirVoix();
    } else {
        synthese.onvoiceschanged = definirVoix;
    }


}


//envoyer les questions en parlant
async function parler() {

    //parler 
    const div_quest_resp = document.querySelector(".div-quest-resp")






    //reconnaissance vocale
    const reconnaissance_vocale = new (window.SpeechRecognition || window.webkitSpeechRecognition);
    //reconnaissance_vocale.lang="fr-FR";

    // Vérifier si la reconnaissance vocale est supportée
    if (!window.SpeechRecognition && !window.webkitSpeechRecognition) {
        console.error("La reconnaissance vocale n'est pas supportée par ce navigateur.");
        return;
    }




    const texte_reconnu = await new Promise((resolve) => {


        reconnaissance_vocale.onresult = (e) => {
            const texteparler = e.results[0][0].transcript;
            resolve(texteparler);

        };


        reconnaissance_vocale.onaudiostart = () => {
            etat_audio.innerHTML = "<p class='p-ecoute'>EN ECOUTE</p>";
            croix.disabled = true;
            boutton_valider.disabled = true;
            croix.style.backgroundColor = "#dde6dd";
            boutton_valider.style.backgroundColor = "#dde6dd";

        };

        reconnaissance_vocale.onend = () => {
            etat_audio.innerHTML = "<p id='etat-audio'>En attente... Appuyer sur le bouton  pour commencer</p> ";
            croix.disabled = false;
            boutton_valider.disabled = false;
            croix.style.backgroundColor = "#6b6ce9";
            boutton_valider.style.backgroundColor = "#6b6ce9";




        };


        reconnaissance_vocale.onerror = (error) => {
            console.error("Erreur de reconnaissance vocale :", error);
        };

        reconnaissance_vocale.start();

    });




    if (texte_reconnu.trim()) {
        //console.log(texte_reconnu)

        inputHidden.value = texte_reconnu;
        //console.log(inputHidden.value)

        if( $(".questions_parler").val().length > 3000  ){
            alert("Veuillez dicter un message plus court")
            return false
        }

        form.addEventListener("submit", function (event) {
            event.preventDefault(); // Empêche le rechargement de la page

        });


        // insérer le texte dans l'input caché
        $("#hidden").val(texte_reconnu);

        // envoyer les données en AJAX sans recharger la page
        var formData = new FormData(document.querySelector(".form-parler"));
        //console.log(formData)
        formData.append("csrfmiddlewaretoken", $("input[name=csrfmiddlewaretoken]").val());

        $.ajax({
            type: "POST",
            url: url_utilise, // 
            data: formData,
            processData: false,
            contentType: false,
            success: function (response) {
             

                $(".div-quest-resp").append(`
                    <br>
                <div class="bubble-blue">
                  <i class="fas fa-user robot-icon" style="color:black; font-size:25px"></i>  
                   <div class="p2-quest"> ${response.questions}</div><br>

                   </div>
                   
                    <div class="bubble-blue">
                  <i class="fas fa-robot robot-icon" style="color:black; font-size:25px"></i>  
                    <div class="p1"> ${response.reponses}  </div>

                </div>
            `);

                function scrollToBottomJQuery() {
                    $(".questions-reponses").animate({ scrollTop: $(".questions-reponses")[0].scrollHeight }, 200);

                }
                scrollToBottomJQuery()

                speak(response.reponses_parler);
            },
            error: function () {
                alert("Une erreur est survenue, veuillez réessayer.");
            }
        });



    }

    else {
        console.log("Texte non reconnu");
    }

}














// charger les elements paginés
var questions_reponses = document.querySelector(".questions-reponses")
var form_pagination = document.querySelector(".form-pagination")
var form_pagination_conver = document.querySelector(".form-pagin-conver")
var div_quest_resp = document.querySelector(".div-quest-resp")
var pag_numero = 1
var form_titre = document.querySelector(".form-input-titre")
var form_apres_suppression = document.querySelector('.form-apres-suppression')
var input_titre=document.querySelector(".input-titre")
var fin_titre=""
//console.log(input_titre,form_titre)


//console.log("mon form",form_pagination)

let scrollhaut
let hauteurcontainer
let plein_ecran


//console.log(form_pagination_conver,"form-pagin",form_pagination)
//console.log(questions_reponses)
var stopScroll = false;

var activeform = form_pagination //formulaire prise
//scroll de la barre de reponses





//suppression des conversations
function suppression() {


    var i_delete = document.querySelectorAll('.i-delete')

    i_delete.forEach(function (i_del) {

        //cloner et remplacer
        const nouveau_del = i_del.cloneNode(true)
        i_del.parentNode.replaceChild(nouveau_del, i_del)

        nouveau_del.addEventListener('click', (event) => {

            if (!confirm("Vous voulez vraiment supprimer cette conversation")) {
                event.preventDefault();
                return false
            }

            pag_numero = 1;
            stopScroll = false;
            activeform = form_apres_suppression
            //console.log(activeform)


            // // Réinitialiser activeform après un délai (sécurité)
            // setTimeout(function() {
            //     activeform = form_pagination_conver;
            //     console.log("Après délai de sécurité:", activeform);
            // }, 3000); // 3 secondes de délai


        })




        //activeform=form_pagination_conver
    })
}









function clickform(){
    let p_conv=document.querySelectorAll('.p-conver')

p_conv.forEach(function (conv) {
    const i_clic=conv.cloneNode(true)
    conv.parentNode.replaceChild(i_clic,conv)

    i_clic.addEventListener("click", () => {
        activeform = form_pagination_conver
        stopScroll = false
        pag_numero = 1
        barrereponse.classList.remove("active");
        

        // On rafraîchit les nouveaux boutons (ceux en DOM)
        document.querySelectorAll(".p-conver").forEach(el => {
            el.style.backgroundColor = "";
        });

        i_clic.style.backgroundColor = "#6b6ce9";


    })

})

}

clickform()
suppression()



//stopScroll = false;


setTimeout(()=>{
    btn_nav.disabled=false
    btn_nav.style.backgroundColor="#6b6ce9"
},1000)



function gestionscroll(elements_scroller, activeform) {


    scrollhaut = elements_scroller.scrollTop; //scroll actuel
    hauteurcontainer = elements_scroller.clientHeight;
    plein_ecran = elements_scroller.scrollHeight // hauteur total de la div


    if (stopScroll) return false;

    if (scrollhaut + hauteurcontainer >= plein_ecran - 10) {
        pag_numero++;
       // console.log("numero _de _page",pag_numero)

        // console.log("numero de page",pag_numero)

        activeform.onsubmit = function (event) {
            event.preventDefault()
            return false;
        };



        if (activeform === form_pagination_conver) {

            $(".input-pagin-conver").val(pag_numero);
            $(".input-pagin").val("");  // vide l’autre
            $(".input-apres-suppression").val("")
            $(".input-titre").val(""); 
           // console.log("on est en form_pagination_conver")

        }

        else if (activeform === form_pagination) {

            $(".input-pagin").val(pag_numero);
            $(".input-pagin-conver").val(""); // vide l’autre
            $(".input-apres-suppression").val("")
            $(".input-titre").val(""); 
           // console.log("on est en  form_pagination")
        }

        else if(activeform===form_apres_suppression) {
            $(".input-apres-suppression").val(pag_numero)
            $(".input-pagin-conver").val("");
            $(".input-pagin").val("");
            $(".input-titre").val(""); 
            //console.log("on est en form_apres_suppression")

        }


        else if(activeform===form_titre){
            $(".input-apres-suppression").val("")
            $(".input-pagin-conver").val("");
            $(".input-pagin").val("");
            $(".input-titre").val(pag_numero)
            // console.log(" valeur de input titre maintenant", $(".input-titre").val())
            // console.log("on est en forme_titre",input_titre,form_titre)
           // console.log("on est en forme form_titre")
        }

        
        


        var formData = new FormData(activeform)
        //console.log("form",activeform,"valeur du 1er input:",$(".input-pagin").val(),"valeur du 2 e input:", $(".input-pagin-conver").val())

        //console.log("separation")


        //envoit des donnéé a ajax
        $.ajax({
            type: "POST",
            url: url_utilise,
            data: formData,
            processData: false,
            contentType: false,

            success: function (response) {
              



                if (response.scroll_discussions) {
                    buttonaudio.disabled=true
                    btn_message.disabled=true
                    btn_nav.disabled=true
                    //console.log(btn_nav)
                    btn_nav.style.backgroundColor="#cccccc"

                    response.scroll_discussions.forEach(function (scroll_disc) {


                        $(div_quest_resp).append(`<br> <div class="bubble-blue">
                           <i class="fas fa-user robot-icon" style="color:black; font-size:25px"></i>

                           <div class="p2-quest"> ${scroll_disc.questions}</div><br>
                           </div>


                           <div class="bubble-blue">
                           <i class="fas fa-robot robot-icon" style="color: black; font-size:25px"></i>
                            <div class="p1">  ${scroll_disc.reponses} </div> <br><br>
                           </div>
                           
                       
                       </div>`)
                       $(".questions-reponses").animate({ scrollTop: $(".questions-reponses")[0].scrollHeight }, 100);

                       //${scroll_disc.image ? `<img src="${scroll_disc.image}" alt="Image de discussion">`:``}
                    })
                    // 


                }

                if(response.has_more){
                    pag_numero = 1
                    //console.log("fin de scroll_disc",pag_numero)
                    stopScroll = true

                    $(".input-pagin").val("");
                    $(".input-pagin-conver").val(""); // vider les inputs
                    $(".input-apres-suppression").val("")

                    buttonaudio.disabled=false
                    btn_message.disabled=false
                    btn_nav.disabled=false
                    btn_nav.style.backgroundColor="#6b6ce9"
                    //activeform=form_titre
                    
                   // console.log("apres form pagination",input_titre,form_titre)
                }

              
                
               



                if (response.disc_conver) {
                    response.disc_conver.forEach(function (disc_conv) {
                        $(div_quest_resp).append(`  <div class="bubble-blue">
                              <i class="fas fa-user robot-icon" style="color:black; font-size:25px"></i>
                               <div class="p2-quest"> ${disc_conv.questions}</div><br>

                               </div>


                                <div class="bubble-blue">
                               <i class="fas fa-robot robot-icon" style="color: black; font-size:25px"></i>
                              <div class="p1"> ${disc_conv.reponses} </div>  <br> 

                               </div>

                                 <br>
                           </div>`)
                           $(".questions-reponses").animate({ scrollTop: $(".questions-reponses")[0].scrollHeight }, 100);
                        //${scroll_disc.image ? `<img src="${disc_conv.image}" alt="Image de discussion">`:``}
                    })


                }


                if(response.has_more_disc_conver){
                    pag_numero = 1
                    //console.log("fin",pag_numero)
                    stopScroll = true


                    $(".input-pagin").val("");
                    $(".input-pagin-conver").val(""); // vider les inputs
                    $(".input-apres-suppression").val("")
                    
                }


                //affichage dynamique des titres de conversation



                //sroll


              


                //afficher les discussions apres suppression
                if (response.disc_affichage) {
                    response.disc_affichage.forEach(function (disc) {
                        $(".questions-reponses").append(`
                             <div class="bubble-blue">
                           <i class="fas fa-user robot-icon" style="color:black; font-size:25px"></i> <div class="p2-quest"> ${disc.questions}</div>
                            </div><br>


                             <div class="bubble-blue">
                           <i class="fas fa-robot robot-icon" style="color: black; font-size:25px"></i> 
                            <div class="p1">   ${disc.reponses} </div>
                             </div> 
                           
                           <br><br>`)
                           $(".questions-reponses").animate({ scrollTop: $(".questions-reponses")[0].scrollHeight }, 100);
                           //${disc_affichage.image ? `<img src="${disc_affichage.image}" alt="Image de discussion">`:``}

                    })

                    
                    //activeform=form_pagination_conver

                     // Réinitialiser l'état de pagination après suppression
                        stopScroll = false;
                        activeform = form_pagination_conver;
                        clickform();
                   
                       

                }


                if(response.has_more_supp){
                    pag_numero = 1
                   // console.log("fin",pag_numero)
                    stopScroll = true

                    $(".input-pagin").val("");
                    $(".input-pagin-conver").val(""); // vider les inputs
                    $(".input-apres-suppression").val("")
                    
                }


                //paginer les titres
                if (response.titre_data) {
                   // console.log("titre")

                    response.titre_data.forEach(function (ti_data) {

                        if($("#convo-"+ti_data.id).length===0){ //verifie si y'a pas de doublons

                        
                        $(".ajout-titre").append(` <form class="form-titre" id="convo-${ti_data.id}">  <input type="hidden" name="conver_id" value="${ti_data.id}">
                            <button type="submit" name="action"  value="afficher" class="p-conver">${ti_data.titre}</button>
                             <button type="submit" name="action" value="supprimer" class="i-delete"><i class="fa-solid fa-trash"></i></button> </form> `)

                        }

                      
                    })

                    $(".ajout-titre").append(`<br>`)
                    clickform()
                    suppression()
                }

                if(response.has_more_titre){
                    pag_numero = 1

                   // console.log("fin de titre",pag_numero)
                    stopScroll = true
                    fin_titre="oui"

                    $(".input-pagin").val("");
                    $(".input-pagin-conver").val(""); // vider les inputs
                    $(".input-apres-suppression").val("")
                    
                }

                    

                
                //reatacher les ecouteurs d'evenements apres modification des titres
                suppression()
                clickform()

              

               


            },

            error: function (error) {

                console.log("erreur lors de l'affichage", error)

                pag_numero--;
                if(pag_numero<1) pag_numero=1
            }

        })

    }

}


//pagination de questions _reponses
questions_reponses.addEventListener("scroll", function () {

    const scrollbas_questions=questions_reponses.scrollTop+questions_reponses.clientHeight>=questions_reponses.scrollHeight //scroll vers le bas
    if(scrollbas_questions){
    
    gestionscroll(questions_reponses, activeform)
    }


})



//pagination des titres
barre_reponse.addEventListener("scroll", () => {

    const scrollbas=barre_reponse.scrollTop+barre_reponse.clientHeight>=barre_reponse.scrollHeight //scroll vers le bas

    if(scrollbas){

    
        if(activeform !=form_titre && fin_titre!="oui"){
            stopScroll=false
        }

    activeform=form_titre
    
    //pag_numero=1

    gestionscroll(barre_reponse, activeform)
    //console.log("barre scrollé",$(".input-titre").val(),activeform)
    //console.log($(".input-titre").val())
    }

})


window.gestionscroll = gestionscroll;
window.suppression = suppression;
window.clickform=clickform;

