package com.zecrilox.photo_finder.presentation.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.navArgument
import com.zecrilox.photo_finder.presentation.home.HomeScreen
import com.zecrilox.photo_finder.presentation.search.SearchScreen

@Composable
fun NavGraph(
    navController: NavHostController,
    startDestination: String = Screen.Home.route
) {
    NavHost(
        navController = navController,
        startDestination = startDestination
    ) {
        composable(Screen.Home.route) {
            HomeScreen(navController = navController)
        }

        composable(Screen.Search.route) {
            SearchScreen(navController = navController)
        }

        composable(
            route = Screen.SearchResults.route,
            arguments = listOf(
                navArgument("query") { type = NavType.StringType }
            )
        ) {
            // SearchResultsScreen will be implemented later
        }

        composable(
            route = Screen.PhotoDetail.route,
            arguments = listOf(
                navArgument("photoId") { type = NavType.StringType }
            )
        ) {
            // PhotoDetailScreen will be implemented later
        }

        composable(Screen.Settings.route) {
            // SettingsScreen will be implemented later
        }
    }
}
