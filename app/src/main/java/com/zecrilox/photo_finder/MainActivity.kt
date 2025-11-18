package com.zecrilox.photo_finderpackage com.zecrilox.photo_finderpackage com.zecrilox.photo_finder



import android.os.Bundle

import androidx.activity.ComponentActivity

import androidx.activity.compose.setContentimport android.os.Bundleimport android.os.Bundle

import androidx.activity.enableEdgeToEdge

import androidx.compose.foundation.layout.fillMaxSizeimport androidx.activity.ComponentActivityimport androidx.activity.ComponentActivity

import androidx.compose.material3.MaterialTheme

import androidx.compose.material3.Surfaceimport androidx.activity.compose.setContentimport androidx.activity.compose.setContent

import androidx.compose.runtime.*

import androidx.compose.ui.Modifierimport androidx.activity.enableEdgeToEdgeimport androidx.activity.enableEdgeToEdge

import androidx.navigation.compose.NavHost

import androidx.navigation.compose.composableimport androidx.compose.foundation.layout.fillMaxSizeimport androidx.compose.foundation.layout.fillMaxSize

import androidx.navigation.compose.rememberNavController

import com.zecrilox.photo_finder.ui.screens.HomeScreenimport androidx.compose.material3.MaterialThemeimport androidx.compose.foundation.layout.padding

import com.zecrilox.photo_finder.ui.screens.SearchScreen

import com.zecrilox.photo_finder.ui.theme.Photo_finderThemeimport androidx.compose.material3.Surfaceimport androidx.compose.material3.Scaffold

import dagger.hilt.android.AndroidEntryPoint

import androidx.compose.ui.Modifierimport androidx.compose.material3.Text

@AndroidEntryPoint

class MainActivity : ComponentActivity() {import androidx.navigation.compose.rememberNavControllerimport androidx.compose.runtime.Composable

    override fun onCreate(savedInstanceState: Bundle?) {

        super.onCreate(savedInstanceState)import com.zecrilox.photo_finder.presentation.navigation.NavGraphimport androidx.compose.ui.Modifier

        enableEdgeToEdge()

        setContent {import com.zecrilox.photo_finder.ui.theme.Photo_finderThemeimport androidx.compose.ui.tooling.preview.Preview

            Photo_finderTheme {

                Surface(import dagger.hilt.android.AndroidEntryPointimport com.zecrilox.photo_finder.ui.theme.Photo_finderTheme

                    modifier = Modifier.fillMaxSize(),

                    color = MaterialTheme.colorScheme.background

                ) {

                    PhotoFinderApp()@AndroidEntryPointclass MainActivity : ComponentActivity() {

                }

            }class MainActivity : ComponentActivity() {    override fun onCreate(savedInstanceState: Bundle?) {

        }

    }    override fun onCreate(savedInstanceState: Bundle?) {        super.onCreate(savedInstanceState)

}

        super.onCreate(savedInstanceState)        enableEdgeToEdge()

@Composable

fun PhotoFinderApp() {        enableEdgeToEdge()        setContent {

    val navController = rememberNavController()

            setContent {            Photo_finderTheme {

    NavHost(

        navController = navController,            Photo_finderTheme {                Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->

        startDestination = "home"

    ) {                Surface(                    Greeting(

        composable("home") {

            HomeScreen(                    modifier = Modifier.fillMaxSize(),                        name = "Android",

                onNavigateToSearch = {

                    navController.navigate("search")                    color = MaterialTheme.colorScheme.background                        modifier = Modifier.padding(innerPadding)

                }

            )                ) {                    )

        }

                            val navController = rememberNavController()                }

        composable("search") {

            SearchScreen(                    NavGraph(navController = navController)            }

                onNavigateBack = {

                    navController.popBackStack()                }        }

                }

            )            }    }

        }

    }        }}

}

    }

}@Composable

fun Greeting(name: String, modifier: Modifier = Modifier) {
    Text(
        text = "Hello $name!",
        modifier = modifier
    )
}

@Preview(showBackground = true)
@Composable
fun GreetingPreview() {
    Photo_finderTheme {
        Greeting("Android")
    }
}